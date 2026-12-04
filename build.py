#!/usr/bin/env python
"""One page, the whole world: the news-image entry for 3 December 2026.
A single 1024 by 1024 newspaper sheet for Thursday 3 December 2026.
All forty-seven stories, their figures and their dates come from the
story lock file: twenty-six regions, each story graded OFFICIAL,
CONFIRMED, REPORTED or CLAIM. Everything is drawn in code with PIL,
no photos, no outside artwork. The Kyiv mall strike leads the page;
the story panels, the world map, the numbers strip and the ALSO list
carry the rest of the day, and a DATE CHECK box names the items that
are not 3 December news at all."""
import math, os, random
from PIL import Image as Img, ImageDraw as Draw, ImageFont as Type
PAGE_W, PAGE_H = 1024, 1024
PAPER = (247, 242, 228)
MIDNAVY = (22, 41, 77)
DARKNAVY = (12, 25, 50)
BRICKRED = (176, 42, 32)
SOOT = (28, 28, 28)
ASHGREY = (112, 108, 98)
SNOW = (255, 255, 255)
HONEY = (255, 214, 90)
SEAWATER = (205, 226, 238)
DRYLAND = (233, 221, 193)
SHORELINE = (140, 124, 90)
HAIRLINE = (190, 182, 160)
FONT_DIR = '/usr/share/fonts/truetype/dejavu'
_FONT_CACHE = {}
def typeface(kind, size):
    # DejaVu lookup, cached; plain PIL default when no file is found.
    wanted = (kind, size)
    if wanted in _FONT_CACHE:
        return _FONT_CACHE[wanted]
    table = {
        'serif': ['DejaVuSerif.ttf'],
        'serifB': ['DejaVuSerif-Bold.ttf'],
        'serifI': ['DejaVuSerif-Italic.ttf', 'DejaVuSerif.ttf'],
        'sans': ['DejaVuSans.ttf'],
        'sansB': ['DejaVuSans-Bold.ttf'],
        'sansI': ['DejaVuSans-Oblique.ttf', 'DejaVuSans.ttf'],
    }
    options = table[kind]
    picked = next(
        (Type.truetype(os.path.join(FONT_DIR, name), size) for name in options
         if os.path.exists(os.path.join(FONT_DIR, name))),
        None)
    _FONT_CACHE[wanted] = picked if picked is not None else Type.load_default()
    return _FONT_CACHE[wanted]
def wrap_text(cv, text, face, maxw):
    # Greedy wrap: keep adding words while the line still fits maxw pixels.
    done, current = [], ''
    for word in text.split(' '):
        trial = (current + ' ' + word).strip()
        fits = cv.textlength(trial, font=face) <= maxw
        if fits:
            current = trial
        if not fits:
            if current:
                done.append(current)
            current = word
    if current:
        done.append(current)
    return done
def draw_para(cv, px, py, rows, face, paint, step):
    # Paint each row, stepping down step pixels; hand back the next y.
    for row in rows:
        cv.text((px, py), row, font=face, fill=paint)
        py += step
    return py
def round_box(cv, box, rad, paint=None, edge=None, thick=1):
    cv.rounded_rectangle(box, radius=rad, fill=paint, outline=edge, width=thick)
def pill_tag(cv, px, py, label, paint, fg, face, pad=4, tall=15):
    # Little rounded label; hands back how wide it came out.
    wide = int(cv.textlength(label, font=face)) + pad * 2
    round_box(cv, [px, py, px + wide, py + tall], 3, paint=paint)
    cv.text((px + pad, py + (tall - face.size) // 2 - 1), label, font=face, fill=fg)
    return wide
def num_disc(cv, cx, cy, rad, num, face):
    # Navy disc, white ring, number centred on (cx, cy).
    cv.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=DARKNAVY, outline=SNOW, width=1)
    label = str(num)
    wide = cv.textlength(label, font=face)
    cv.text((cx - wide / 2, cy - face.size / 2 - 1), label, font=face, fill=SNOW)
GRADE_PAINT = {
    'OFFICIAL': ((31, 95, 168), SNOW),
    'CONFIRMED': ((46, 125, 50), SNOW),
    'REPORTED': ((201, 138, 27), (58, 42, 0)),
    'CLAIM': (BRICKRED, SNOW)}
def grade_pill(cv, px, py, grade):
    paint, fg = GRADE_PAINT[grade]
    return pill_tag(cv, px, py, grade, paint, fg, typeface('sansB', 8))
def fact_badge(cv, px, py, label, maxw):
    # Navy badge whose right edge sits at px; hands back its left edge.
    face = typeface('sansB', 9)
    wide = int(cv.textlength(label, font=face)) + 12
    wide = min(wide, maxw)
    round_box(cv, [px - wide, py, px, py + 17], 3, paint=DARKNAVY)
    cv.text((px - wide / 2 - cv.textlength(label, font=face) / 2, py + 3), label, font=face, fill=SNOW)
    return px - wide
# ~~~ story data ~~~
# Panels are stories 2 to 13. kicker names place and region, badge the hardest fact.
PANEL_DATA = [
    {'num': 2, 'kicker': 'INDIA · PARLIAMENT', 'grade': 'CONFIRMED', 'badge': '177–65',
     'head': 'RAJYA SABHA PASSES DELIMITATION',
     'fact': "Lok Sabha grows 543 → 850 seats; women's quota 33% after the redraw.",
     'scene': 'parliament'},
    {'num': 3, 'kicker': 'CLIMATE · WORLD', 'grade': 'OFFICIAL', 'badge': '2.05°C',
     'head': 'THE FIRST MONTH OVER 2°C',
     'fact': 'November averaged 2.05°C above pre-industrial — the first whole month past 2°C.',
     'scene': 'climate'},
    {'num': 4, 'kicker': 'STRAIT OF HORMUZ', 'grade': 'CLAIM', 'badge': 'MINE HIT',
     'head': 'IRGC CLAIMS TANKER HIT A MINE',
     'fact': 'Tanker explodes and burns on the southern route; vessel unnamed; Reuters cannot verify.',
     'scene': 'tanker_hormuz'},
    {'num': 5, 'kicker': 'WASHINGTON · USA', 'grade': 'CONFIRMED', 'badge': 'SMUGGLED',
     'head': 'HUANG ADMITS CHIP SMUGGLING',
     'fact': 'Nvidia chief tells the Senate panel after a 3-hour grilling: chips are being smuggled.',
     'scene': 'capitol'},
    {'num': 6, 'kicker': 'GAZA', 'grade': 'CONFIRMED', 'badge': '500 IN 60 DAYS',
     'head': '500 TROOPS TO GAZA IN 60 DAYS',
     'fact': 'Gen. Jeffers: ISF contingent from Morocco, Kosovo, Albania; base at Rafah; no US troops.',
     'scene': 'gaza_force'},
    {'num': 7, 'kicker': 'PARIS · EUROPE', 'grade': 'CONFIRMED', 'badge': 'NUCLEAR PACT',
     'head': 'DENMARK–FRANCE NUCLEAR PACT',
     'fact': 'Paris declaration of intent on nuclear deterrence; no weapons on Danish soil.',
     'scene': 'paris_pact'},
    {'num': 8, 'kicker': 'BERLIN · GERMANY', 'grade': 'CONFIRMED', 'badge': 'ENVOY SUMMONED',
     'head': 'BERLIN SUMMONS RUSSIAN ENVOY',
     'fact': 'After a drone damaged the German embassy in Kyiv; more IRIS-T missiles pledged.',
     'scene': 'embassy'},
    {'num': 9, 'kicker': 'RIYADH · SAUDI ARABIA', 'grade': 'CONFIRMED', 'badge': '4 HURT',
     'head': 'MISSILE DEBRIS HITS RIYADH TOWER',
     'fact': 'Houthi cruise missile intercepted; debris falls on an Olaya office tower; 4 hurt.',
     'scene': 'riyadh_tower'},
    {'num': 10, 'kicker': 'ZHUHAI · CHINA', 'grade': 'REPORTED', 'badge': 'MACH 1.5',
     'head': 'CHINA SHOWS LIGHT STEALTH FIGHTER',
     'fact': 'AVIC unveils a Light Dual-Mode Fighter at Zhuhai: single-engine, Mach 1.5.',
     'scene': 'jet'},
    {'num': 11, 'kicker': 'OHIO · USA', 'grade': 'CONFIRMED', 'badge': '2,567 BALLOTS',
     'head': 'OHIO RECOUNT BEGINS',
     'fact': 'Lucas County, District 44; 2,567 early ballots found uncounted; certified R +40 → D +312.',
     'scene': 'ohio'},
    {'num': 12, 'kicker': 'CANADA', 'grade': 'CONFIRMED', 'badge': 'MISS 2030',
     'head': 'CANADA TO MISS 2030 TARGET',
     'fact': 'PM Carney admits about a 25% cut vs the 40–45% goal; Net-Zero Action Agenda.',
     'scene': 'canada'},
    {'num': 13, 'kicker': 'GAZA', 'grade': 'REPORTED', 'badge': '20,000 TENTS',
     'head': '20,000 TENTS FLOODED IN GAZA',
     'fact': 'Storm wrecks 67 displacement sites; 4,902 families hit; a boy, 5, drowns.',
     'scene': 'tents'}]
# ~~~ also list ~~~
# ALSO rows: (number, headline, outlet and grade, claim?) — outlet stays grey in parens.
ALSO_DATA = [
    [14, 'UN: 33 killed in 3 days of Russian strikes', 'UN HRMMU · OFFICIAL', False],
    [15, 'Trump cheers Nobel chair ouster on Truth Social', 'TRUTH SOCIAL · REPORTED', False],
    [16, 'Sensex falls a third straight day, −263', 'BSE · REPORTED', False],
    [17, 'Salesforce sinks ~10% after a soft forecast', 'MARKETS · REPORTED', False],
    [18, 'El Niño strongest on record, UN weather agency says', 'WMO · OFFICIAL', False],
    [19, 'González returns to Venezuela after 2 years in exile', 'AP · CONFIRMED', False],
    [20, 'Ethiopia: Abiy to become president next April', 'PARLIAMENT · REPORTED', False],
    [21, 'Le Pen vows to revoke Palestine recognition if elected', 'FRANCE · REPORTED', False],
    [22, 'Russia summons UK and French envoys over fake call', 'REUTERS · CONFIRMED', False],
    [23, 'Ukraine fires hundreds of drones; Russia claims 918 down', 'DAILY SUMMARY · REPORTED', False],
    [24, 'Nepal declares 3,915 missing flood victims dead', 'NEPAL · CONFIRMED', False],
    [25, 'Spain: PP and Vox begin coalition talks, 186 of 350', 'SPAIN · CONFIRMED', False],
    [26, 'Russia strikes two cargo ships in the Black Sea', 'BLACK SEA · REPORTED', False],
    [27, 'Kushner and Witkoff meet Putin in Moscow', 'US ENVOYS · CONFIRMED', False],
    [28, 'Papua unrest: at least 17 killed, early reports say', 'INDONESIA · REPORTED', False],
    [29, 'Pentagon: China tested a weapon in orbit', 'PENTAGON · REPORTED', False],
    [30, 'Fitzpatrick leads Hero World Challenge at −7; Woods +5', 'GOLF · CONFIRMED', False],
    [31, 'Six Bennett MPs break away to join Eisenkot talks', 'ISRAEL · CONFIRMED', False],
    [32, "Five killed in fire at Russia's Sarov nuclear centre", 'BBC · REPORTED', False],
    [33, "Berkshire rises 0.39% the day after Buffett's death", 'MARKETS · REPORTED', False],
    [34, 'Boy, 5, drowns as Gaza storm floods 67 sites', 'GAZA · REPORTED', False],
    [35, 'Four Syrian soldiers killed in Saudi incident', 'AP · CONFIRMED', False],
    [36, 'Bolivia ex-army chief gets 15 years over 2024 uprising', 'LA PAZ · CONFIRMED', False],
    [37, 'Lebanon refers Hezbollah explosives case to top court', 'BEIRUT · CONFIRMED', False],
    [38, 'Vatican report: nuns and friars abused by superiors', 'VATICAN · REPORTED', False],
    [39, 'Hasina: return could be delayed, extradition demanded', 'DHAKA · REPORTED', False],
    [40, "UAE withdraws from Quad mediating Sudan's war", 'ABU DHABI · CONFIRMED', False],
    [41, "South Korea upholds ex-first lady's 5-year sentence", 'SEOUL · CONFIRMED', False],
    [42, 'Kim ends first state visit to China with Tianjin tour', 'BEIJING · CONFIRMED', False],
    [43, 'Trump clears Syria for US defence aid', 'WASHINGTON · REPORTED', False],
    [44, 'Haiti, Salvadoran troops push to retake Carrefour', 'PORT-AU-PRINCE · CONFIRMED', False],
    [45, 'Four children killed in Houthi drone strike on Yemen tent', 'YEMEN · REPORTED', False],
    [46, 'Judge tosses Trump case against Maine trans athletes', 'MAINE · CONFIRMED', False],
    [47, 'Court allows execution of Fort Hood shooter Nidal Hasan', 'US APPEALS · CONFIRMED', False]]
UTC_ROWS = [
    ('06:50 UTC', 'Kyiv mall hit (08:50 Kyiv)'),
    ('10:41 UTC', 'Rajya Sabha passes bills, New Delhi'),
    ('13:44 UTC', 'Four Syrian soldiers killed, Saudi base'),
    ('15:00 UTC', 'Huang testifies to Senate (10:00 ET)'),
    ('17:25 UTC', 'Jeffers: 500 troops to Gaza (60 days)')]
NUMBER_CELLS = [
    ('4', 'killed in the Kyiv mall strike', 'KYIV · 3 DEC'),
    ('177', 'Rajya Sabha votes for delimitation', 'NEW DELHI · 3 DEC'),
    ('2.05°C', 'November above pre-industrial', 'COPERNICUS · A FIRST'),
    ('−14%', 'Bitcoin falls to about $52,000', 'CRYPTO · 24H'),
    ('20,000', 'tents flooded in Gaza', 'GAZA · STORM'),
    ('500', 'ISF troops to Gaza in 60 days', 'GAZA · FORCE')]
MAP_MARKS = [  # (number, label, lon, lat, label dx, dy)
    (1, 'Kyiv, Ukraine', 30.5, 50.5, 10, 6),
    (2, 'New Delhi', 77.2, 28.6, 0, -12),
    (3, 'Strait of Hormuz', 56.5, 26.5, 16, 10),
    (4, 'Washington, DC', -77.0, 38.9, 16, -14),
    (5, 'Rafah, Gaza', 34.25, 31.25, 12, 10),
    (6, 'Paris', 2.35, 48.85, -6, -16),
    (7, 'Berlin', 13.4, 52.5, 12, -12),
    (8, 'Riyadh', 46.7, 24.6, -14, 10),
    (9, 'Zhuhai, China', 113.5, 22.2, 10, -12),
    (10, 'Toledo, Ohio', -83.5, 41.7, -14, -12)]
MAP_INDEX = [
    ('1', 'Kyiv, Ukraine — hero'),
    ('2', 'New Delhi'),
    ('3', 'Strait of Hormuz'),
    ('4', 'Washington, DC'),
    ('5', 'Rafah, Gaza'),
    ('6', 'Paris'),
    ('7', 'Berlin'),
    ('8', 'Riyadh'),
    ('9', 'Zhuhai, China'),
    ('10', 'Toledo, Ohio'),
    ('—', 'WORLD — Nov +2.05°C, no pin')]
# ~~~ scenes ~~~
# Every scene is a flat, detailed drawing for its own story.
# (ox, oy, ow, oh) is the scene box; each scene draws inside it.
def art_hero(cv, ox, oy, ow, oh):
    # Sky first: a navy gradient that lightens as it nears the lawn.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(10 + 16 * t), int(22 + 26 * t), int(48 + 44 * t)))
    stars = random.Random(7)
    for _s in range(52):
        sx, sy = ox + stars.randint(2, ow - 3), oy + stars.randint(2, int(oh * 0.5))
        r = stars.choice([1, 1, 2])
        cv.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 244, 200))
    # A pale moon, one darker crater on its face.
    cv.ellipse([ox + ow - 48, oy + 8, ox + ow - 18, oy + 38], fill=(246, 239, 206))
    cv.ellipse([ox + ow - 41, oy + 15, ox + ow - 31, oy + 25], fill=(226, 216, 176))
    ground = oy + oh - 24  # ground line
    mid = ox + ow // 2
    # The lawn, plus the pale path climbing to the porch.
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(15, 50, 33))
    cv.rectangle([ox, ground, ox + ow, ground + 3], fill=(27, 76, 47))
    cv.polygon([(mid - 20, ground), (mid + 20, ground), (mid + 34, oy + oh), (mid - 34, oy + oh)],
               fill=(216, 198, 152))
    stone = (203, 170, 108)
    stone_hi = (232, 202, 142)
    stone_lo = (172, 140, 86)
    glow = (255, 216, 112)
    halflit = (206, 158, 84)
    dimdark = (74, 66, 54)
    chance = random.Random(3)
    # Two low wings flank the centre, each two floors high with its own windows.
    for left, right in ((ox + 10, mid - 62), (mid + 62, ox + ow - 10)):
        cv.rectangle([left, ground - 62, right, ground], fill=stone_lo)
        cv.rectangle([left, ground - 62, right, ground - 57], fill=stone_hi)
        # A pale band marks the floor split; a darker plinth runs along the base.
        cv.rectangle([left, ground - 36, right, ground - 33], fill=stone)
        cv.rectangle([left, ground - 3, right, ground], fill=(140, 112, 66))
        span = right - left
        for k in range(4):
            colx = left + 9 + k * (span - 18) / 3
            cv.rectangle([colx - 2, ground - 57, colx + 2, ground], fill=stone_hi)
        for wy, hh in ((ground - 49, 10), (ground - 29, 8)):
            count = max(2, int(span / 15))
            for k in range(count):
                colx = left + 10 + k * (span - 20) / max(count - 1, 1)
                pick = chance.random()
                tone = glow if pick < 0.55 else (halflit if pick < 0.82 else dimdark)
                wide = 5 if (hh == 10 and k == 2) else 3
                cv.rectangle([colx - wide, wy, colx + wide, wy + hh], fill=tone)
    # The middle block rises one floor higher than either wing.
    cv.rectangle([mid - 62, ground - 84, mid + 62, ground], fill=stone)
    cv.rectangle([mid - 62, ground - 84, mid + 62, ground - 79], fill=stone_hi)
    # Behind the pediment a drum carries arched windows: pale bands
    # above and below it, a bright strip on its left face and a
    # shadowed one on the right to make it read round, and window
    # lights that vary — warm, half-dim, one dark.
    cv.rectangle([mid - 30, ground - 122, mid + 30, ground - 98], fill=stone)
    cv.rectangle([mid - 30, ground - 122, mid - 25, ground - 98], fill=(222, 186, 122))
    cv.rectangle([mid + 19, ground - 122, mid + 30, ground - 98], fill=(190, 156, 94))
    cv.rectangle([mid - 33, ground - 124, mid + 33, ground - 122], fill=stone_hi)
    cv.rectangle([mid - 33, ground - 100, mid + 33, ground - 98], fill=stone_lo)
    drum_tones = (glow, halflit, glow, dimdark, glow)
    for win_k in range(5):
        winx = mid - 24 + win_k * 12
        cv.rectangle([winx - 1, ground - 118, winx + 7, ground - 116], fill=stone_hi)
        cv.rectangle([winx, ground - 116, winx + 6, ground - 104], fill=drum_tones[win_k])
    # The dome crowns it all, ribbed, with a band at its base.
    cv.pieslice([mid - 46, ground - 158, mid + 46, ground - 96], 180, 360, fill=stone_hi)
    cv.rectangle([mid - 46, ground - 130, mid + 46, ground - 127], fill=stone_lo)
    # Shade the dome's right side, add narrowing rib arcs that meet
    # at the lantern foot, and the dome becomes a ribbed shell
    # rather than a plain half-circle.
    cv.pieslice([mid - 46, ground - 158, mid + 46, ground - 96], 300, 360, fill=(210, 172, 110))
    for shrink in (0.64, 0.34):
        cv.arc([mid - 46 * shrink, ground - 158, mid + 46 * shrink, ground - 96], 180, 360,
               fill=stone_lo, width=1)
    cv.line([(mid, ground - 156), (mid, ground - 130)], fill=stone_lo, width=1)
    # A lantern caps the dome, its pole rising into the flag: the cloth
    # hangs just under the top edge with open sky above it, three
    # dusk-toned bands rippling gently (the middle lifted, the far end
    # a touch darker), a small navy chakra in the white band.
    cv.rectangle([mid - 8, ground - 158, mid + 8, ground - 155], fill=stone_lo)
    cv.rectangle([mid - 5, ground - 166, mid + 5, ground - 156], fill=stone)
    cv.rectangle([mid - 3, ground - 164, mid - 1, ground - 159], fill=glow)
    cv.rectangle([mid + 1, ground - 164, mid + 3, ground - 159], fill=glow)
    cv.line([(mid, ground - 164), (mid, ground - 178)], fill=(216, 204, 168), width=2)
    stripes = ((238, 138, 54), (240, 236, 224), (22, 118, 44))
    rise = (0, -1, -1, 0)
    for bi, bcol in enumerate(stripes):
        band_y = ground - 177 + bi * 4
        for part in range(3):
            seg_x = mid + 1 + part * 8
            tint = (1.06, 1.0, 0.84)[part]
            tinted = tuple(min(255, int(c * tint)) for c in bcol)
            cv.polygon([(seg_x, band_y + rise[part]), (seg_x + 8, band_y + rise[part + 1]),
                        (seg_x + 8, band_y + 4 + rise[part + 1]), (seg_x, band_y + 4 + rise[part])],
                       fill=tinted)
    cv.ellipse([mid + 12, ground - 173, mid + 15, ground - 170], outline=(32, 52, 120), width=1)
    cv.point((mid + 13, ground - 171), fill=(32, 52, 120))
    cv.ellipse([mid - 2, ground - 180, mid + 3, ground - 176], fill=(232, 202, 142))
    # The pediment, a round medallion set into it.
    cv.polygon([(mid - 62, ground - 84), (mid + 62, ground - 84), (mid, ground - 100)], fill=stone_hi)
    cv.ellipse([mid - 6, ground - 97, mid + 6, ground - 85], fill=stone_lo)
    # Two stepped bands under the pediment give the portico a layered
    # entablature instead of bare columns.
    cv.rectangle([mid - 58, ground - 80, mid + 58, ground - 78], fill=(188, 156, 96))
    cv.rectangle([mid - 58, ground - 78, mid + 58, ground - 76], fill=stone_lo)
    # Six columns stand in a shaded recess; each carries a dark strip
    # down its right edge so it reads against the pale facade.
    cv.rectangle([mid - 56, ground - 76, mid + 56, ground - 12], fill=(182, 148, 90))
    for k in range(6):
        colx = mid - 45 + k * 18
        cv.rectangle([colx - 3, ground - 72, colx + 3, ground - 16], fill=(240, 214, 152))
        cv.rectangle([colx + 1, ground - 72, colx + 3, ground - 16], fill=(166, 132, 78))
        cv.rectangle([colx - 3, ground - 72, colx - 2, ground - 16], fill=(252, 232, 178))
        cv.rectangle([colx - 5, ground - 75, colx + 5, ground - 72], fill=stone_hi)
        cv.rectangle([colx - 6, ground - 76, colx + 6, ground - 75], fill=(172, 140, 86))
        cv.rectangle([colx - 5, ground - 71, colx + 5, ground - 70], fill=(166, 132, 78))
        cv.rectangle([colx - 5, ground - 16, colx + 5, ground - 13], fill=stone_lo)
    # A dark door, two warm windows glowing behind the columns.
    cv.rectangle([mid - 8, ground - 50, mid + 8, ground - 16], fill=(52, 40, 26))
    for winx in (mid - 35, mid + 28):
        cv.rectangle([winx, ground - 64, winx + 7, ground - 52], fill=glow)
    for step_i in range(3):
        cv.rectangle([mid - 54 + step_i * 6, ground - 15 + step_i * 5, mid + 54 - step_i * 6, ground - 11 + step_i * 5],
                     fill=stone_hi if step_i % 2 == 0 else stone)
    # A tree on each side of the lawn: slim trunk on the ground line,
    # a forked branch, and a crown of three stacked tones — the two
    # crowns lean apart, so they never look like twins.
    for tx, th, lean in ((ox + 18, 30, 1), (ox + ow - 26, 26, -1)):
        cv.polygon([(tx - 3, ground), (tx - 1, ground - th), (tx + 1, ground - th),
                    (tx + 3, ground)], fill=(60, 40, 20))
        cv.polygon([(tx - 3, ground), (tx, ground - th + 6), (tx + 3, ground)],
                   fill=(74, 50, 26))
        cv.ellipse([tx - 15, ground - th - 14, tx + 12, ground - th + 5], fill=(13, 54, 32))
        cv.ellipse([tx - 7 - 4 * lean, ground - th - 21, tx + 13, ground - th - 2],
                   fill=(19, 72, 40))
        cv.ellipse([tx - 11, ground - th - 25, tx + 3 + 3 * lean, ground - th - 11],
                   fill=(30, 98, 52))
    # Warm floodlight pools at the bottom of the steps.
    cv.ellipse([mid - 58, ground - 6, mid + 58, ground + 8], fill=(255, 220, 130))
def art_alaska(cv, ox, oy, ow, oh):
    # A cold northern sea beneath a steel-blue sky.
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(18, 44, 76))
    cv.rectangle([ox, oy, ox + ow, oy + int(oh * 0.45)], fill=(28, 62, 100))
    # Snow-topped peaks rise behind the little town.
    cv.polygon([(ox, oy + 40), (ox + 34, oy + 14), (ox + 72, oy + 40)], fill=(56, 82, 118))
    cv.polygon([(ox + 52, oy + 40), (ox + 96, oy + 8), (ox + 138, oy + 40)], fill=(46, 70, 104))
    for pkx, pky in ((ox + 34, oy + 14), (ox + 96, oy + 8)):
        cv.polygon([(pkx - 7, pky + 9), (pkx, pky), (pkx + 7, pky + 9), (pkx + 2, pky + 6),
                    (pkx, pky + 10), (pkx - 3, pky + 6)], fill=(236, 242, 246))
    shore = oy + oh - 6
    # The town sits on a rocky strip of shore.
    cv.polygon([(ox, oy + 38), (ox + 128, oy + 38), (ox + 118, shore), (ox, shore)], fill=(38, 34, 30))
    # Three harbour cottages: walls, pitched roofs, chimneys, doors, warm windows.
    for hx, wall, roof, puff in ((30, (128, 94, 62), (74, 46, 30), False),
                                 (60, (104, 96, 88), (52, 52, 60), False),
                                 (90, (140, 104, 66), (84, 40, 34), True)):
        house_y = oy + oh - 26
        cv.rectangle([ox + hx, house_y, ox + hx + 24, shore], fill=wall)
        cv.polygon([(ox + hx - 3, house_y), (ox + hx + 12, house_y - 10), (ox + hx + 27, house_y)], fill=roof)
        cv.rectangle([ox + hx + 17, house_y - 13, ox + hx + 21, house_y - 6], fill=(60, 50, 44))
        if puff:
            cv.ellipse([ox + hx + 15, house_y - 20, ox + hx + 24, house_y - 13], fill=(212, 216, 220))
            cv.ellipse([ox + hx + 20, house_y - 24, ox + hx + 27, house_y - 18], fill=(198, 204, 210))
        cv.rectangle([ox + hx + 4, house_y + 6, ox + hx + 10, house_y + 13], fill=(255, 214, 110))
        cv.rectangle([ox + hx + 15, house_y + 7, ox + hx + 21, shore], fill=(52, 38, 26))
    # A great wave wall towers over the harbour, painted in two blues.
    cv.polygon([(ox + 128, shore), (ox + 132, oy + 22), (ox + 150, oy + 10), (ox + 178, oy + 8),
                (ox + 205, oy + 16), (ox + ow, oy + 12), (ox + ow, shore)], fill=(34, 104, 146))
    cv.polygon([(ox + 140, shore), (ox + 146, oy + 26), (ox + 164, oy + 16), (ox + 190, oy + 16),
                (ox + 210, oy + 24), (ox + ow, oy + 20), (ox + ow, shore)], fill=(66, 140, 178))
    # White foam scallops ride the crest, spray bursting off the top.
    for fx, fy, fr in ((ox + 140, oy + 19, 5), (ox + 152, oy + 12, 6), (ox + 166, oy + 9, 6),
                       (ox + 182, oy + 9, 6), (ox + 198, oy + 13, 5), (ox + 214, oy + 11, 5),
                       (ox + 230, oy + 13, 4)):
        cv.ellipse([fx - fr, fy - fr + 2, fx + fr, fy + fr - 1], fill=(238, 247, 250))
    for sx, sy, sr in ((ox + 198, oy + 10, 4), (ox + 211, oy + 7, 3), (ox + 223, oy + 12, 3),
                       (ox + 187, oy + 5, 3)):
        cv.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(238, 247, 250))
    for wy in (shore - 8, shore - 3):
        cv.line([(ox + 118, wy), (ox + ow, wy)], fill=(150, 205, 225), width=2)
    # A lighthouse on the point: tapering tower, red band, lamp room.
    light_x = ox + ow - 30
    cv.polygon([(light_x, shore), (light_x + 4, oy + 18), (light_x + 12, oy + 18), (light_x + 16, shore)],
               fill=(232, 228, 220))
    cv.polygon([(light_x + 2, oy + 36), (light_x + 14, oy + 36), (light_x + 15, oy + 44), (light_x + 1, oy + 44)],
               fill=(198, 44, 32))
    cv.rectangle([light_x + 3, oy + 12, light_x + 13, oy + 18], fill=(52, 48, 44))
    cv.rectangle([light_x + 5, oy + 13, light_x + 11, oy + 17], fill=(255, 222, 96))
    cv.polygon([(light_x + 1, oy + 12), (light_x + 15, oy + 12), (light_x + 8, oy + 6)], fill=(52, 48, 44))
    # No loose beam streaks here: the glowing lamp room alone says
    # lighthouse — the old twin beams only read as stray yellow
    # scratches across sky and wave.
def art_climate(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(13, 19, 36))
    stars = random.Random(11)
    for _s in range(40):
        sx, sy = ox + stars.randint(2, ow - 3), oy + stars.randint(2, oh - 3)
        cv.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(220, 225, 240))
    # Paint the bottom band first so the planet sits in front:
    # open sea below the living half, a smoking city below the burnt half.
    cv.rectangle([ox, oy + 45, ox + 94, oy + oh], fill=(22, 58, 94))
    cv.arc([ox + 6, oy + 41, ox + 34, oy + 51], 0, 180, fill=(130, 185, 225), width=2)
    cv.arc([ox + 30, oy + 43, ox + 54, oy + 52], 0, 180, fill=(130, 185, 225), width=2)
    city_tone = (33, 29, 43)
    for blk_x, blk_w, roof_h in ((110, 14, 40), (124, 12, 45), (136, 16, 37), (158, 13, 43),
                                (171, 12, 39), (190, 14, 47), (204, 16, 48), (220, 13, 47),
                                (233, 14, 48)):
        cv.rectangle([ox + blk_x, oy + roof_h, ox + blk_x + blk_w, oy + oh], fill=city_tone)
        if roof_h <= 42:
            cv.rectangle([ox + blk_x + 3, oy + roof_h + 4, ox + blk_x + 5, oy + roof_h + 7],
                         fill=(255, 190, 90))
            cv.rectangle([ox + blk_x + blk_w - 5, oy + roof_h + 9, ox + blk_x + blk_w - 3, oy + roof_h + 12],
                         fill=(255, 190, 90))
    # Two smokestacks with drifting plumes, kept away from thermometer and badge.
    cv.rectangle([ox + 146, oy + 24, ox + 153, oy + oh], fill=city_tone)
    cv.rectangle([ox + 145, oy + 24, ox + 154, oy + 27], fill=(52, 44, 54))
    for ex2, ey2, ew2, eh2 in ((143, 17, 154, 24), (148, 11, 161, 18), (156, 6, 172, 13)):
        cv.ellipse([ox + ex2, oy + ey2, ox + ew2, oy + eh2], fill=(108, 105, 118))
    cv.rectangle([ox + 181, oy + 30, ox + 187, oy + oh], fill=city_tone)
    cv.rectangle([ox + 180, oy + 30, ox + 188, oy + 33], fill=(52, 44, 54))
    for ex2, ey2, ew2, eh2 in ((170, 23, 182, 30), (162, 18, 176, 24)):
        cv.ellipse([ox + ex2, oy + ey2, ox + ew2, oy + eh2], fill=(108, 105, 118))
    pcx, pcy, pr = ox + 88, oy + 27, 27
    # The planet itself: living blue left, scorched dry earth right,
    # divided by one straight vertical edge — and nothing may break
    # the circle's rim.
    cv.ellipse([pcx - pr, pcy - pr, pcx + pr, pcy + pr], fill=(46, 104, 164))
    cv.pieslice([pcx - pr, pcy - pr, pcx + pr, pcy + pr], -90, 90, fill=(176, 104, 54))
    # Dry patches sit inside the scorched half, well clear of the rim.
    cv.ellipse([pcx + 7, pcy - 15, pcx + 16, pcy - 9], fill=(160, 88, 44))
    cv.ellipse([pcx + 6, pcy + 3, pcx + 18, pcy + 10], fill=(160, 88, 44))
    # Landmasses on the blue half: larger, better-shaped continents plus
    # an island, ice caps sized to stay inside the rim.
    cv.polygon([(pcx - 23, pcy - 11), (pcx - 15, pcy - 18), (pcx - 7, pcy - 15), (pcx - 4, pcy - 7),
                (pcx - 9, pcy - 2), (pcx - 17, pcy - 1), (pcx - 23, pcy - 5)], fill=(84, 148, 88))
    cv.polygon([(pcx - 20, pcy + 4), (pcx - 11, pcy + 2), (pcx - 6, pcy + 9), (pcx - 9, pcy + 16),
                (pcx - 14, pcy + 20), (pcx - 20, pcy + 13)], fill=(84, 148, 88))
    cv.polygon([(pcx - 6, pcy + 10), (pcx - 2, pcy + 13), (pcx - 5, pcy + 17), (pcx - 8, pcy + 14)],
               fill=(84, 148, 88))
    cv.ellipse([pcx - 18, pcy - 22, pcx - 4, pcy - 16], fill=(238, 244, 248))
    cv.ellipse([pcx - 15, pcy + 17, pcx - 1, pcy + 23], fill=(238, 244, 248))
    # A few hairline cracks cross the dry earth, all inside the rim —
    # no flames, nothing sticking out of the circle.
    cv.line([(pcx + 5, pcy - 13), (pcx + 9, pcy - 5), (pcx + 6, pcy + 3), (pcx + 11, pcy + 11)],
            fill=(116, 66, 32), width=1)
    cv.line([(pcx + 14, pcy - 17), (pcx + 17, pcy - 9), (pcx + 15, pcy - 2)],
            fill=(116, 66, 32), width=1)
    # A pale atmosphere arc hugs the living edge.
    cv.arc([pcx - pr, pcy - pr, pcx + pr, pcy + pr], 100, 260, fill=(110, 170, 225), width=2)
    # The thermometer, one big plain object: tube, red column, bulb, ticks.
    thx = ox + ow - 40
    cv.rounded_rectangle([thx - 8, oy + 20, thx + 8, oy + oh - 15], radius=8, fill=(242, 242, 236),
                         outline=(170, 170, 164), width=1)
    cv.rectangle([thx - 3, oy + 24, thx + 3, oy + oh - 20], fill=(206, 52, 26))
    cv.ellipse([thx - 11, oy + oh - 25, thx + 11, oy + oh - 3], fill=(206, 52, 26))
    cv.ellipse([thx - 11, oy + oh - 25, thx + 11, oy + oh - 3], outline=(146, 36, 20), width=2)
    for mark in (oy + 26, oy + 33, oy + 40):
        cv.line([(thx + 8, mark), (thx + 14, mark)], fill=(96, 96, 96), width=2)
def art_capitol(cv, ox, oy, ow, oh):
    # Dusk sky in deep blue-slate, so the white Capitol stands clear
    # of it — the old ember wash sat too near the pale stone.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(76 - 34 * t), int(84 - 36 * t), int(110 - 46 * t)))
    ground = oy + oh - 7
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(50, 66, 50))
    mid = ox + ow // 2
    pale = (233, 227, 211)
    midstone = (194, 186, 166)
    darkstone = (168, 158, 138)
    # A bigger Capitol: long shaded front, two wings, columned centre.
    cv.rectangle([mid - 88, oy + 24, mid + 88, ground], fill=pale)
    cv.rectangle([mid - 88, oy + 24, mid + 88, oy + 27], fill=midstone)
    cv.rectangle([mid - 88, ground - 3, mid + 88, ground], fill=darkstone)
    cv.rectangle([mid - 88, oy + 38, mid + 88, oy + 40], fill=midstone)
    # Two rows of wing windows, a few lit, kept away from the portico.
    for wy in (oy + 30, oy + 42):
        for k in range(14):
            winx = mid - 82 + k * 12
            if winx <= mid - 24 or winx >= mid + 18:
                litup = (k * 7 + (3 if wy == oy + 42 else 0)) % 5 == 0
                cv.rectangle([winx, wy, winx + 6, wy + 5],
                             fill=(255, 200, 110) if litup else (102, 98, 90),
                             outline=darkstone)
                cv.line([(winx + 3, wy), (winx + 3, wy + 5)], fill=darkstone, width=1)
    # The portico: a band above, then white columns edged with shadow.
    cv.rectangle([mid - 37, oy + 24, mid + 37, oy + 28], fill=darkstone)
    for k in range(7):
        colx = mid - 30 + k * 10
        cv.rectangle([colx - 3, oy + 28, colx + 2, ground - 3], fill=(250, 248, 240))
        cv.rectangle([colx + 2, oy + 28, colx + 4, ground - 3], fill=(172, 164, 148))
        cv.rectangle([colx - 4, oy + 26, colx + 4, oy + 28], fill=(250, 248, 240))
        cv.rectangle([colx - 4, ground - 5, colx + 4, ground - 3], fill=(172, 164, 148))
    # A drum of arched windows, then a ribbed dome large enough to name the place.
    cv.rectangle([mid - 18, oy + 14, mid + 18, oy + 24], fill=pale)
    cv.rectangle([mid - 18, oy + 14, mid + 18, oy + 16], fill=midstone)
    for arch_k in range(4):
        winx = mid - 13 + arch_k * 7
        cv.rectangle([winx, oy + 18, winx + 3, oy + 23], fill=(102, 98, 90))
    cv.pieslice([mid - 27, oy + 0, mid + 27, oy + 20], 180, 360, fill=(250, 248, 240))
    for off in (-18, -9, 9, 18):
        cv.line([(mid, oy + 1), (mid + off, oy + 15)], fill=(198, 190, 172), width=1)
    cv.line([(mid - 25, oy + 10), (mid + 25, oy + 10)], fill=(198, 190, 172), width=1)
    cv.rectangle([mid - 27, oy + 18, mid + 27, oy + 21], fill=midstone)
    # Steps climbing to the centre doors.
    cv.rectangle([mid - 16, ground - 3, mid + 16, ground], fill=darkstone)
    # The Stars and Stripes, small, on a pole at the dome's very top:
    # a blue canton over red and white stripes.
    cv.rectangle([mid - 1, oy + 0, mid + 1, oy + 8], fill=(52, 52, 56))
    for stripe_i, stripe_col in enumerate(((178, 34, 34), (255, 255, 255), (178, 34, 34),
                                           (255, 255, 255), (178, 34, 34), (255, 255, 255))):
        cv.rectangle([mid + 1, oy + stripe_i, mid + 13, oy + stripe_i + 1], fill=stripe_col)
    cv.rectangle([mid + 1, oy + 0, mid + 6, oy + 3], fill=(40, 60, 140))
    # Two fighter jets: the disc and grade chip cover the top-left sky,
    # so one jet flies low across the left wing (dark on pale stone)
    # and the second crosses open sky right of the dome — long body,
    # swept wing, tail fin, a contrail behind each.
    for jx, jy, trail in ((ox + 62, oy + 33, (198, 192, 178)), (ox + 176, oy + 9, (255, 255, 255))):
        cv.line([(jx - 26, jy + 3), (jx - 11, jy + 1)], fill=trail, width=1)
        cv.polygon([(jx - 10, jy), (jx + 8, jy - 1), (jx + 12, jy + 1), (jx + 8, jy + 3),
                    (jx - 8, jy + 3)], fill=(10, 10, 16))
        cv.polygon([(jx - 9, jy), (jx - 12, jy - 4), (jx - 5, jy)], fill=(10, 10, 16))
        cv.polygon([(jx - 2, jy + 3), (jx + 2, jy + 7), (jx + 6, jy + 3)], fill=(10, 10, 16))
def art_lebanon(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(212, 225, 238))
    ground = oy + oh - 6
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(168, 178, 168))
    # A second, paler sheet behind the report, its blue-grey edge
    # showing above and left of it — the old dark UN flag block sat
    # sliced behind the paper, its globe halved at the top edge, and
    # read as a stray black flag shape.
    cv.rectangle([ox + 16, oy + 14, ox + 120, oy + 42], fill=(203, 218, 232),
                 outline=(168, 184, 200))
    cv.line([(ox + 24, oy + 19), (ox + 112, oy + 19)], fill=(170, 185, 200), width=1)
    # A faint olive sprig on the open right side, soft against the sky.
    cv.line([(ox + 216, oy + 46), (ox + 224, oy + 36)], fill=(140, 152, 110), width=2)
    cv.line([(ox + 224, oy + 36), (ox + 231, oy + 26)], fill=(140, 152, 110), width=2)
    for leaf_x, leaf_y in ((211, 38), (220, 41), (217, 30), (227, 33), (226, 24)):
        cv.ellipse([ox + leaf_x, oy + leaf_y, ox + leaf_x + 8, oy + leaf_y + 3], fill=(158, 168, 128))
    # The cedar of Lebanon, drawn before the report so the paper stays
    # on top: three flat canopy slabs with upturned tips and dark
    # undersides — the level, tiered shape of a real cedar, not a pine.
    tree_x = ox + 166
    cv.rectangle([tree_x - 3, oy + 34, tree_x + 3, ground], fill=(92, 62, 32))
    cv.line([(tree_x, oy + 36), (tree_x - 15, oy + 27)], fill=(92, 62, 32), width=2)
    cv.line([(tree_x, oy + 36), (tree_x + 13, oy + 28)], fill=(92, 62, 32), width=2)
    for tier_y, tier_l, tier_r, tone in ((oy + 13, tree_x - 24, tree_x + 6, (20, 106, 58)),
                                         (oy + 22, tree_x - 30, tree_x + 28, (24, 116, 62)),
                                         (oy + 29, tree_x - 36, tree_x + 34, (18, 98, 54))):
        cv.polygon([(tier_l, tier_y + 5), (tier_l + 5, tier_y), (tier_r - 5, tier_y), (tier_r, tier_y + 5),
                    (tier_r - 8, tier_y + 7), (tier_l + 8, tier_y + 7)], fill=tone)
        cv.line([(tier_l + 8, tier_y + 7), (tier_r - 8, tier_y + 7)], fill=(12, 74, 40), width=1)
    # The report itself: folded corner, ruled lines, red UN stamp —
    # set right and down so no corner slides under the grade chip.
    doc_x, doc_y = ox + 28, oy + 23
    cv.rectangle([doc_x, doc_y, doc_x + 104, doc_y + 28], fill=(255, 255, 250), outline=(148, 138, 118))
    cv.polygon([(doc_x + 92, doc_y), (doc_x + 104, doc_y + 12), (doc_x + 92, doc_y + 12)],
               fill=(226, 220, 204))
    for k in range(3):
        cv.line([(doc_x + 8, doc_y + 7 + k * 7), (doc_x + 70, doc_y + 7 + k * 7)],
                fill=(96, 96, 96), width=1)
    cv.ellipse([doc_x + 76, doc_y + 12, doc_x + 100, doc_y + 26], outline=BRICKRED, width=2)
    cv.text((doc_x + 82, doc_y + 15), 'UN', font=typeface('sansB', 8), fill=BRICKRED)
def art_ukraine(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(28, 32, 46))
    ground = oy + oh - 9
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(16, 16, 22))
    # The apartment block: roof line, windows lit and dark, feet on the ground.
    bx, bw = ox + 14, 82
    cv.rectangle([bx, oy + 18, bx + bw, ground], fill=(66, 60, 54))
    cv.rectangle([bx, oy + 18, bx + bw, oy + 21], fill=(44, 40, 36))
    # A cornice line under the roofline, soot halos where flames
    # stand, scorch streaks running down the facade from each flame.
    cv.rectangle([bx, oy + 21, bx + bw, oy + 23], fill=(96, 88, 78))
    for flame_x in (bx + 12, bx + 38, bx + 64):
        cv.ellipse([flame_x - 13, oy + 12, flame_x + 13, oy + 21], fill=(30, 26, 24))
        cv.rectangle([flame_x - 6, oy + 21, flame_x + 6, oy + 27], fill=(47, 41, 37))
    # A small roof vent box at the clear right end of the roofline.
    cv.rectangle([bx + 79, oy + 14, bx + 89, oy + 18], fill=(80, 74, 66))
    cv.line([(bx + 81, oy + 16), (bx + 87, oy + 16)], fill=(40, 37, 33), width=1)
    for rr in range(2):
        for cc in range(4):
            wx, wy = bx + 9 + cc * 19, oy + 26 + rr * 13
            smashed = (rr, cc) == (0, 3)
            if smashed:
                # A window smashed dark, its panes cracked across.
                cv.rectangle([wx, wy, wx + 11, wy + 8], fill=(24, 22, 22),
                             outline=(120, 112, 100))
                cv.line([(wx + 1, wy + 1), (wx + 10, wy + 7)],
                        fill=(168, 164, 150), width=1)
                cv.line([(wx + 10, wy + 1), (wx + 4, wy + 8)],
                        fill=(168, 164, 150), width=1)
            if not smashed:
                lit = (rr * 4 + cc) % 3 != 2
                tone = (255, 172, 62) if lit else (38, 36, 34)
                if (rr, cc) == (1, 1):
                    tone = (198, 118, 44)  # half-lit: one lamp still on inside
                cv.rectangle([wx, wy, wx + 11, wy + 8], fill=tone,
                             outline=(30, 27, 24))
    # Smoke goes first, two layered banks of puffs climbing off the roof.
    for sx, sy, sr in ((bx + 14, oy + 10, 6), (bx + 32, oy + 7, 8), (bx + 54, oy + 8, 7),
                       (bx + 74, oy + 11, 6), (bx + 90, oy + 14, 5)):
        cv.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(120, 120, 128))
    for sx, sy, sr in ((bx + 22, oy + 6, 5), (bx + 44, oy + 4, 6), (bx + 64, oy + 5, 5),
                       (bx + 84, oy + 8, 5)):
        cv.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(172, 172, 178))
    # Flames with white-hot cores stand tall off the roof.
    for flame_x, flame_h in ((bx + 12, 15), (bx + 38, 20), (bx + 64, 13)):
        cv.polygon([(flame_x - 10, oy + 19), (flame_x, oy + 19 - flame_h), (flame_x + 10, oy + 19),
                    (flame_x + 4, oy + 25), (flame_x - 4, oy + 25)], fill=(255, 122, 10))
        cv.polygon([(flame_x - 5, oy + 19), (flame_x, oy + 19 - flame_h + 6), (flame_x + 5, oy + 19)],
                   fill=(255, 214, 64))
        cv.polygon([(flame_x - 2, oy + 19), (flame_x, oy + 19 - flame_h + 11), (flame_x + 2, oy + 19)],
                   fill=(255, 244, 190))
    # A faint searchlight cone falls from the drone toward the block
    # and pools on the ground at the building's right foot — drawn
    # first, so the drone sits on top of its own beam.
    qx, qy = ox + 156, oy + 22
    cv.polygon([(qx - 3, qy + 10), (qx + 3, qy + 10), (ox + 128, ground), (ox + 100, ground)],
               fill=(56, 62, 78))
    cv.ellipse([ox + 102, ground - 3, ox + 126, ground + 1], fill=(74, 80, 96))
    # The quadcopter: four rotor discs on arms, body, gimbal eye —
    # moved left and down so no rotor tip slides under the badge,
    # the body lifted a step off the sky so it reads as a machine,
    # not some dark blob.
    for arm_x, arm_y in ((-13, -5), (13, -5), (-13, 5), (13, 5)):
        cv.line([(qx, qy), (qx + arm_x, qy + arm_y)], fill=(140, 140, 146), width=2)
        cv.ellipse([qx + arm_x - 7, qy + arm_y - 3, qx + arm_x + 7, qy + arm_y + 1],
                   fill=(172, 172, 178))
    cv.rectangle([qx - 9, qy - 4, qx + 9, qy + 4], fill=(110, 110, 118))
    cv.ellipse([qx - 4, qy + 4, qx + 4, qy + 11], fill=(148, 148, 156))
    cv.ellipse([qx - 2, qy + 6, qx + 2, qy + 10], fill=(30, 30, 36))
    # The embassy flag, pole planted on the ground line.
    flag_x = ox + ow - 44
    cv.line([(flag_x, ground), (flag_x, ground - 26)], fill=(130, 130, 130), width=2)
    cv.rectangle([flag_x, ground - 26, flag_x + 38, ground - 21], fill=(18, 18, 18))
    cv.rectangle([flag_x, ground - 21, flag_x + 38, ground - 16], fill=(204, 22, 22))
    cv.rectangle([flag_x, ground - 16, flag_x + 38, ground - 11], fill=(255, 210, 0))
def art_mexico(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(238, 214, 170))
    cv.rectangle([ox, oy, ox + ow, oy + 20], fill=(146, 186, 218))
    cv.ellipse([ox + 186, oy + 3, ox + 204, oy + 21], fill=(255, 220, 120))
    ground = oy + oh - 12
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(120, 100, 78))
    # The tall leaning block: roof band, tilted window pairs, a door.
    cv.polygon([(ox + 10, oy + 16), (ox + 92, oy + 11), (ox + 97, ground), (ox + 6, ground)],
               fill=(216, 172, 118))
    cv.polygon([(ox + 10, oy + 16), (ox + 92, oy + 11), (ox + 93, oy + 18), (ox + 11, oy + 23)],
               fill=(178, 124, 82))
    for wx, wy in ((ox + 22, oy + 27), (ox + 66, oy + 24), (ox + 24, oy + 36), (ox + 68, oy + 33)):
        cv.polygon([(wx, wy), (wx + 12, wy - 2), (wx + 12, wy + 6), (wx, wy + 8)],
                   fill=(88, 128, 158))
    cv.rectangle([ox + 22, ground - 11, ox + 34, ground], fill=(96, 64, 40))
    # One slab of the roof band's lower edge has slipped and tilted
    # where the split begins — the crack grows from this broken edge.
    cv.polygon([(ox + 49, oy + 17), (ox + 63, oy + 16), (ox + 61, oy + 21), (ox + 50, oy + 22)],
               fill=(150, 100, 64))
    # The crack itself: a fine dark branching split down the full
    # height of the block, from the broken roof edge to the rubble.
    cv.line([(ox + 56, oy + 19), (ox + 48, oy + 25), (ox + 58, oy + 31), (ox + 49, oy + 38),
             (ox + 52, ground)], fill=(43, 22, 12), width=2)
    cv.line([(ox + 48, oy + 25), (ox + 36, oy + 28)], fill=(43, 22, 12), width=1)
    cv.line([(ox + 58, oy + 31), (ox + 71, oy + 35)], fill=(43, 22, 12), width=1)
    cv.line([(ox + 49, oy + 38), (ox + 38, oy + 41)], fill=(43, 22, 12), width=1)
    # A little debris dropped right at the foot of the crack line.
    cv.rectangle([ox + 43, ground - 2, ox + 48, ground], fill=(140, 104, 70))
    cv.rectangle([ox + 59, ground - 3, ox + 65, ground], fill=(140, 104, 70))
    # Rubble piled up at the foot of the crack.
    cv.polygon([(ox + 38, ground), (ox + 52, ground - 7), (ox + 66, ground)], fill=(168, 128, 88))
    cv.polygon([(ox + 58, ground), (ox + 68, ground - 5), (ox + 78, ground)], fill=(150, 112, 76))
    cv.rectangle([ox + 82, ground - 4, ox + 90, ground], fill=(150, 112, 76))
    cv.ellipse([ox + 30, ground - 3, ox + 38, ground], fill=(158, 120, 82))
    # The upright block: cornice, a full window grid, a door.
    cv.rectangle([ox + 116, oy + 15, ox + 238, ground], fill=(196, 148, 104))
    cv.rectangle([ox + 116, oy + 15, ox + 238, oy + 19], fill=(164, 116, 74))
    for wy in (oy + 23, oy + 32):
        for wx in (ox + 124, ox + 150, ox + 176, ox + 202):
            cv.rectangle([wx, wy, wx + 14, wy + 6], fill=(88, 128, 158))
    cv.rectangle([ox + 216, ground - 12, ox + 228, ground], fill=(96, 64, 40))
    # A crack torn across the street before both buildings.
    cv.line([(ox + 4, ground + 6), (ox + 40, ground + 3), (ox + 74, ground + 7), (ox + 110, ground + 4),
             (ox + 146, ground + 8), (ox + 182, ground + 4), (ox + 216, ground + 7), (ox + 243, ground + 5)],
            fill=(50, 36, 24), width=3)
    cv.line([(ox + 74, ground + 7), (ox + 82, ground + 11)], fill=(50, 36, 24), width=2)
    cv.line([(ox + 182, ground + 4), (ox + 176, ground + 10)], fill=(50, 36, 24), width=2)
    # People on the street by the rubble, small beside the buildings.
    for px, shirt in ((ox + 104, (200, 60, 40)), (ox + 128, (40, 110, 160)),
                      (ox + 146, (60, 140, 60))):
        cv.ellipse([px - 3, ground - 15, px + 3, ground - 9], fill=(222, 180, 140))
        cv.rectangle([px - 4, ground - 9, px + 4, ground - 4], fill=shirt)
        cv.line([(px - 2, ground - 4), (px - 3, ground)], fill=(52, 44, 38), width=2)
        cv.line([(px + 2, ground - 4), (px + 3, ground)], fill=(52, 44, 38), width=2)
    # Dust hanging low at street level.
    for dx, dy, dr in ((ox + 40, ground - 5, 8), (ox + 104, ground - 4, 9), (ox + 214, ground - 5, 7)):
        cv.ellipse([dx - dr, dy - dr // 2, dx + dr, dy + dr // 2], fill=(228, 204, 164))
def art_caliquake(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(120, 130, 150))
    # Storm clouds gather overhead.
    for clx, cly, clr in ((ox + 40, oy + 10, 16), (ox + 90, oy + 7, 20), (ox + 150, oy + 11, 16),
                          (ox + 200, oy + 8, 14)):
        cv.ellipse([clx - clr, cly - clr // 2, clx + clr, cly + clr // 2], fill=(70, 76, 92))
    # A broken elevated freeway behind it all: the left span still
    # stands on its pillars, the right span's broken end has sunk
    # toward the road while its far end stays up, rebar sticking out.
    cv.rectangle([ox, oy + 25, ox + 118, oy + 28], fill=(96, 96, 102))
    cv.line([(ox, oy + 23), (ox + 118, oy + 23)], fill=(150, 150, 158), width=1)
    cv.rectangle([ox + 28, oy + 28, ox + 32, oy + 37], fill=(80, 80, 86))
    cv.rectangle([ox + 84, oy + 28, ox + 88, oy + 37], fill=(80, 80, 86))
    cv.polygon([(ox + 144, oy + 30), (ox + ow, oy + 24), (ox + ow, oy + 27), (ox + 148, oy + 31),
                (ox + 144, oy + 33)], fill=(96, 96, 102))
    cv.rectangle([ox + 222, oy + 27, ox + 226, oy + 36], fill=(80, 80, 86))
    for rebar_y in (30, 31, 32):
        cv.line([(ox + 145, oy + rebar_y), (ox + 139, oy + rebar_y + 2)], fill=(45, 45, 50), width=1)
    # Slanted rain, denser than before.
    for k in range(26):
        rx = ox + 5 + k * 9 + (k % 3)
        ln = 13 if k % 4 == 0 else 10
        cv.line([(rx, oy + 33 - ln), (rx - 5, oy + 33)], fill=(200, 210, 225), width=1)
    # The cracked freeway (road band y+30..44, flood below it).
    ground = oy + 44
    cv.polygon([(ox, oy + 32), (ox + ow, oy + 30), (ox + ow, ground), (ox, ground)], fill=(88, 88, 92))
    cv.line([(ox, oy + 38), (ox + ow, oy + 36)], fill=(255, 220, 80), width=2)
    for dash_k in range(5):
        lx = ox + 12 + dash_k * 46
        cv.line([(lx, oy + 40), (lx + 18, oy + 39)], fill=(240, 240, 240), width=2)
    # Cracks across the road surface.
    cv.line([(ox + 60, oy + 30), (ox + 66, oy + 38), (ox + 58, ground)], fill=(30, 30, 34), width=2)
    cv.line([(ox + 160, oy + 30), (ox + 152, oy + 38), (ox + 158, ground)], fill=(30, 30, 34), width=2)
    # The fallen span section, lying across the road under the break.
    cv.polygon([(ox + 126, oy + 35), (ox + 145, oy + 34), (ox + 147, oy + 38), (ox + 128, oy + 39)],
               fill=(88, 88, 94))
    cv.line([(ox + 129, oy + 36), (ox + 144, oy + 35)], fill=(150, 150, 158), width=1)
    # Palm trees at the roadside.
    for px in (ox + 26, ox + ow - 30):
        cv.line([(px, ground), (px + 4, oy + 32)], fill=(90, 70, 40), width=3)
        for tilt in (-3, -1, 1, 3):
            cv.arc([px - 16 + tilt * 4, oy + 22, px + 20 + tilt * 4, oy + 38], 180, 360,
                   fill=(40, 120, 60), width=3)
    # A freeway sign, storm-blown askew on two posts, white shield.
    cv.line([(ox + 168, oy + 31), (ox + 169, oy + 19)], fill=(70, 70, 74), width=2)
    cv.line([(ox + 187, oy + 31), (ox + 188, oy + 22)], fill=(70, 70, 74), width=2)
    cv.polygon([(ox + 159, oy + 7), (ox + 195, oy + 10), (ox + 195, oy + 22), (ox + 159, oy + 19)],
               fill=(24, 96, 52))
    cv.ellipse([ox + 171, oy + 9, ox + 183, oy + 18], outline=(255, 255, 255), width=2)
    # Flood water fills the bottom.
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(52, 110, 150))
    cv.arc([ox + 6, ground - 2, ox + 60, ground + 10], 0, 180, fill=(180, 220, 240), width=2)
    cv.arc([ox + 150, ground - 2, ox + 210, ground + 10], 0, 180, fill=(180, 220, 240), width=2)
    # Two cars sit in the flood, whole silhouettes, water at the wheel hubs.
    for car_x, car_col in ((ox + 92, (200, 60, 40)), (ox + 148, (38, 92, 150))):
        cv.rectangle([car_x, ground - 1, car_x + 42, ground + 7], fill=car_col)
        cv.polygon([(car_x + 8, ground - 1), (car_x + 14, ground - 7), (car_x + 30, ground - 7),
                    (car_x + 36, ground - 1)], fill=car_col)
        cv.rectangle([car_x + 15, ground - 6, car_x + 21, ground - 2], fill=(196, 222, 234))
        cv.rectangle([car_x + 23, ground - 6, car_x + 29, ground - 2], fill=(196, 222, 234))
        for wx in (car_x + 8, car_x + 32):
            cv.ellipse([wx - 4, ground + 3, wx + 4, ground + 11], fill=(24, 24, 28))
    # A third car, mustard yellow, nosing into the flood on the right.
    car_x, car_col = ox + 198, (216, 164, 44)
    cv.rectangle([car_x, ground - 1, car_x + 40, ground + 7], fill=car_col)
    cv.polygon([(car_x + 7, ground - 1), (car_x + 13, ground - 7), (car_x + 28, ground - 7),
                (car_x + 34, ground - 1)], fill=car_col)
    cv.rectangle([car_x + 14, ground - 6, car_x + 20, ground - 2], fill=(196, 222, 234))
    cv.rectangle([car_x + 22, ground - 6, car_x + 27, ground - 2], fill=(196, 222, 234))
    for wx in (car_x + 7, car_x + 30):
        cv.ellipse([wx - 4, ground + 3, wx + 4, ground + 11], fill=(24, 24, 28))
def art_slopaganda(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(58, 48, 78))
    # One real Oxford tower, shifted left and grown: a broad tapering
    # shaft behind the dictionary's right page, clear of the robot's
    # shoulder — spire, pinnacles, lit windows on the parts of the
    # tower that peek past the book.
    tower_x = ox + 140
    tower_tone = (90, 78, 114)
    cv.polygon([(tower_x - 12, oy + 50), (tower_x - 8, oy + 19), (tower_x + 8, oy + 19), (tower_x + 12, oy + 50)],
               fill=tower_tone)
    cv.polygon([(tower_x - 9, oy + 19), (tower_x, oy + 8), (tower_x + 9, oy + 19)], fill=tower_tone)
    cv.polygon([(tower_x - 2, oy + 9), (tower_x, oy + 4), (tower_x + 2, oy + 9)], fill=tower_tone)
    cv.ellipse([tower_x - 2, oy + 3, tower_x + 2, oy + 6], fill=(255, 214, 110))
    cv.polygon([(tower_x - 13, oy + 22), (tower_x - 10, oy + 14), (tower_x - 7, oy + 22)], fill=tower_tone)
    cv.polygon([(tower_x + 7, oy + 22), (tower_x + 10, oy + 14), (tower_x + 13, oy + 22)], fill=tower_tone)
    cv.rectangle([tower_x - 2, oy + 12, tower_x + 2, oy + 17], fill=(255, 214, 110))
    # A column of lit windows down the shaft's right face, clear of
    # the book's right edge — the tower read as a rocket or pencil
    # while its windows hid behind the page.
    cv.rectangle([tower_x + 5, oy + 27, tower_x + 11, oy + 33], fill=(255, 214, 110))
    cv.rectangle([tower_x + 5, oy + 36, tower_x + 11, oy + 41], fill=(255, 214, 110))
    cv.rectangle([tower_x + 5, oy + 44, tower_x + 11, oy + 48], fill=(255, 214, 110))
    # The open dictionary, its headword on the left page.
    book_x, book_y = ox + 10, oy + 24
    cv.polygon([(book_x, book_y), (book_x + 66, book_y - 4), (book_x + 66, book_y + 22), (book_x, book_y + 26)],
               fill=(250, 244, 224))
    cv.polygon([(book_x + 66, book_y - 4), (book_x + 134, book_y), (book_x + 134, book_y + 26), (book_x + 66, book_y + 22)],
               fill=(242, 234, 208))
    cv.text((book_x + 6, book_y + 2), 'slopaganda', font=typeface('sansB', 9), fill=BRICKRED)
    for k in range(2):
        cv.line([(book_x + 7, book_y + 13 + k * 6), (book_x + 58, book_y + 10 + k * 6)],
                fill=(120, 110, 90), width=1)
        cv.line([(book_x + 74, book_y + 10 + k * 6), (book_x + 126, book_y + 13 + k * 6)],
                fill=(120, 110, 90), width=1)
    # The robot, a full bust: head, jaw grille, neck, torso — moved
    # left and down so its antenna stays clear of the badge zone.
    rob_x, rob_y = ox + 160, oy + 25
    cv.rectangle([rob_x - 4, rob_y + 24, rob_x + 36, oy + oh], fill=(128, 133, 145))
    cv.rectangle([rob_x + 6, rob_y + 26, rob_x + 26, oy + oh - 2], fill=(104, 109, 122))
    for lamp_x in (rob_x + 10, rob_x + 17, rob_x + 24):
        cv.ellipse([lamp_x, oy + oh - 8, lamp_x + 4, oy + oh - 4], fill=(255, 96, 60))
    cv.rectangle([rob_x + 11, rob_y + 20, rob_x + 21, rob_y + 25], fill=(104, 109, 122))
    cv.rectangle([rob_x, rob_y, rob_x + 32, rob_y + 21], fill=(152, 157, 167), outline=(88, 88, 98), width=2)
    cv.rectangle([rob_x + 6, rob_y + 6, rob_x + 12, rob_y + 12], fill=(255, 60, 40))
    cv.rectangle([rob_x + 20, rob_y + 6, rob_x + 26, rob_y + 12], fill=(255, 60, 40))
    for bar_k in range(4):
        cv.line([(rob_x + 8 + bar_k * 5, rob_y + 16), (rob_x + 8 + bar_k * 5, rob_y + 19)],
                fill=(70, 70, 78), width=2)
    cv.ellipse([rob_x - 5, rob_y + 8, rob_x - 1, rob_y + 14], fill=(255, 220, 90))
    cv.ellipse([rob_x + 33, rob_y + 8, rob_x + 37, rob_y + 14], fill=(255, 220, 90))
    cv.line([(rob_x + 3, rob_y), (rob_x - 6, rob_y - 8)], fill=(152, 157, 167), width=2)
    cv.ellipse([rob_x - 10, rob_y - 12, rob_x - 4, rob_y - 6], fill=(255, 220, 90))
    # Slop drips from the jaw onto the dictionary's right page.
    cv.line([(rob_x + 4, rob_y + 21), (rob_x + 2, rob_y + 28)], fill=(120, 170, 60), width=3)
    for dx, dy, dr, tone in ((ox + 128, oy + 44, 6, (120, 170, 60)),
                             (ox + 142, oy + 47, 5, (200, 120, 40)),
                             (ox + 160, oy + 50, 4, (90, 140, 190))):
        cv.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=tone)
def art_bbc(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(228, 222, 206))
    ground = oy + oh - 8
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(122, 112, 94))
    # The low wing comes first, on the left, roofline below disc and chip.
    cv.rectangle([ox + 8, oy + 30, ox + 78, ground], fill=(232, 222, 198),
                 outline=(158, 146, 118))
    cv.rectangle([ox + 8, oy + 30, ox + 78, oy + 33], fill=(198, 186, 148))
    for wx, ww, tone in ((ox + 16, 12, (92, 112, 142)),
                         (ox + 37, 10, (255, 196, 92)),
                         (ox + 57, 12, (60, 74, 96))):
        cv.rectangle([wx, oy + 35, wx + ww, ground - 4], fill=tone,
                     outline=(158, 146, 118))
        cv.line([(wx, oy + 40), (wx + ww, oy + 40)], fill=(228, 222, 206),
                width=1)
    # The Broadcasting House tower, moved right so it starts clear of
    # the chip zone: pediment, clock face with hands only, side windows, door.
    tower_x = ox + 78
    cv.rectangle([tower_x, oy + 12, tower_x + 40, ground], fill=(240, 232, 212), outline=(158, 146, 118))
    cv.polygon([(tower_x - 2, oy + 12), (tower_x + 20, oy + 3), (tower_x + 42, oy + 12)], fill=(198, 186, 148))
    cv.rectangle([tower_x, oy + 12, tower_x + 40, oy + 14], fill=(206, 196, 160))
    cv.ellipse([tower_x + 12, oy + 20, tower_x + 28, oy + 36], fill=(252, 252, 246),
               outline=(88, 88, 88), width=1)
    cv.line([(tower_x + 20, oy + 28), (tower_x + 20, oy + 23)], fill=SOOT, width=2)
    cv.line([(tower_x + 20, oy + 28), (tower_x + 24, oy + 30)], fill=SOOT, width=2)
    win_tones = ((92, 112, 142), (255, 196, 92), (60, 74, 96), (92, 112, 142))
    slot = 0
    for wy in (oy + 22, oy + 32):
        for wx in (tower_x + 4, tower_x + 29):
            cv.rectangle([wx, wy, wx + 7, wy + 6], fill=win_tones[slot],
                         outline=(158, 146, 118))
            slot += 1
    cv.rectangle([tower_x + 13, ground - 9, tower_x + 27, ground], fill=(96, 74, 48))
    # The open review booklet, narrowed down: two pages, ruled lines, no words.
    book_x, book_y = ox + 124, oy + 15
    cv.polygon([(book_x, book_y + 4), (book_x + 21, book_y), (book_x + 21, book_y + 26), (book_x, book_y + 30)],
               fill=(255, 255, 250), outline=(150, 140, 120))
    cv.polygon([(book_x + 21, book_y), (book_x + 42, book_y + 4), (book_x + 42, book_y + 30), (book_x + 21, book_y + 26)],
               fill=(246, 240, 224), outline=(150, 140, 120))
    for k in range(3):
        cv.line([(book_x + 4, book_y + 8 + k * 6), (book_x + 17, book_y + 5 + k * 6)],
                fill=(170, 164, 148), width=1)
        cv.line([(book_x + 25, book_y + 5 + k * 6), (book_x + 38, book_y + 8 + k * 6)],
                fill=(170, 164, 148), width=1)
    # The reviewer's stamp: an empty red ring on the right-hand page.
    cv.ellipse([book_x + 26, book_y + 17, book_x + 40, book_y + 29], outline=BRICKRED, width=2)
    # A magnifying glass over the booklet — set so its ring never
    # touches the badge: the top-right arc stays left of the badge edge.
    mag_x, mag_y, mag_r = ox + 156, oy + 29, 14
    cv.ellipse([mag_x - mag_r, mag_y - mag_r, mag_x + mag_r, mag_y + mag_r], outline=DARKNAVY, width=4)
    cv.ellipse([mag_x - mag_r, mag_y - mag_r, mag_x + mag_r, mag_y + mag_r], outline=(255, 255, 255), width=1)
    cv.line([(mag_x + mag_r - 5, mag_y + mag_r - 5), (mag_x + mag_r + 6, mag_y + mag_r + 6)], fill=DARKNAVY, width=5)
def art_ecoduct(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(168, 205, 235))
    # The sun sits in the clear sky gap right of the stag's head (it
    # used to sit behind the head and read as a pasted halo), hills below.
    cv.ellipse([ox + 131, oy + 2, ox + 145, oy + 16], fill=(255, 240, 180))
    cv.polygon([(ox, oy + 34), (ox + 64, oy + 24), (ox + 128, oy + 34)], fill=(120, 170, 100))
    cv.polygon([(ox + 118, oy + 34), (ox + 186, oy + 25), (ox + ow, oy + 34)], fill=(100, 155, 90))
    # The freeway runs along the very bottom.
    road_y = oy + oh - 10
    cv.rectangle([ox, road_y, ox + ow, oy + oh], fill=(90, 90, 94))
    for k in range(6):
        lx = ox + 6 + k * 40
        cv.line([(lx, road_y + 5), (lx + 20, road_y + 5)], fill=(255, 220, 80), width=2)
    # Cars passing underneath: body, cabin, window, wheels on the road.
    for car_x, car_col in ((ox + 52, (200, 60, 40)), (ox + 148, (40, 110, 180)),
                           (ox + 214, (240, 240, 240))):
        cv.rectangle([car_x, road_y - 3, car_x + 24, road_y + 5], fill=car_col)
        cv.polygon([(car_x + 5, road_y - 3), (car_x + 9, road_y - 8), (car_x + 16, road_y - 8), (car_x + 20, road_y - 3)],
                   fill=car_col)
        cv.rectangle([car_x + 10, road_y - 7, car_x + 15, road_y - 4], fill=(190, 216, 230))
        for wx in (car_x + 6, car_x + 18):
            cv.ellipse([wx - 3, road_y + 3, wx + 3, road_y + 9], fill=(22, 22, 26))
    # The crossing itself: two piers, a soil deck, grass on top at y+26.
    for px in (ox + 34, ox + ow - 48):
        cv.rectangle([px, oy + 36, px + 10, road_y], fill=(110, 96, 80))
    cv.rectangle([ox, oy + 30, ox + ow, oy + 36], fill=(96, 74, 48))
    cv.rectangle([ox, oy + 26, ox + ow, oy + 30], fill=(74, 140, 74))
    # Fence posts and a rail along the back of the deck.
    for fx in range(ox + 8, ox + ow - 4, 22):
        cv.line([(fx, oy + 22), (fx, oy + 26)], fill=(90, 64, 36), width=2)
    cv.line([(ox + 4, oy + 22), (ox + ow - 4, oy + 22)], fill=(90, 64, 36), width=1)
    # Shrubs rooted in the grass at each end of the deck.
    for tx in (ox + 30, ox + ow - 38):
        cv.rectangle([tx - 1, oy + 23, tx + 2, oy + 26], fill=(90, 60, 30))
        cv.ellipse([tx - 10, oy + 18, tx + 12, oy + 26], fill=(40, 110, 60))
    # The stag stands in the clear middle: legs on the grass, neck up, branched antlers.
    deer_x, deer_y = ox + 90, oy + 26
    for lx in (deer_x + 3, deer_x + 8, deer_x + 19, deer_x + 24):
        cv.line([(lx, deer_y - 6), (lx, deer_y)], fill=(120, 82, 44), width=2)
    cv.ellipse([deer_x, deer_y - 13, deer_x + 27, deer_y - 5], fill=(150, 105, 60))
    cv.polygon([(deer_x + 20, deer_y - 11), (deer_x + 27, deer_y - 17), (deer_x + 31, deer_y - 14),
                (deer_x + 25, deer_y - 7)], fill=(150, 105, 60))
    cv.ellipse([deer_x + 26, deer_y - 19, deer_x + 35, deer_y - 13], fill=(150, 105, 60))
    cv.ellipse([deer_x + 32, deer_y - 16, deer_x + 35, deer_y - 13], fill=(60, 40, 24))
    cv.line([(deer_x + 29, deer_y - 18), (deer_x + 27, deer_y - 24)], fill=(110, 76, 40), width=2)
    cv.line([(deer_x + 27, deer_y - 24), (deer_x + 23, deer_y - 25)], fill=(110, 76, 40), width=1)
    cv.line([(deer_x + 27, deer_y - 24), (deer_x + 28, deer_y - 27)], fill=(110, 76, 40), width=1)
    cv.line([(deer_x + 29, deer_y - 18), (deer_x + 33, deer_y - 23)], fill=(110, 76, 40), width=2)
    cv.line([(deer_x + 33, deer_y - 23), (deer_x + 36, deer_y - 23)], fill=(110, 76, 40), width=1)
    cv.polygon([(deer_x, deer_y - 11), (deer_x - 4, deer_y - 8), (deer_x, deer_y - 6)], fill=(120, 82, 44))
def art_kalshi(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(203, 207, 218))
    ground = oy + oh - 10
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(138, 132, 118))
    # A courthouse in blue-grey stone: pediment, outlined columns, dark
    # steps — shaded stone against a deeper sky, no more cream on cream.
    mid = ox + 92
    cv.polygon([(mid - 56, oy + 22), (mid, oy + 6), (mid + 56, oy + 22)], fill=(176, 184, 198),
               outline=(88, 98, 114))
    cv.ellipse([mid - 5, oy + 13, mid + 5, oy + 21], fill=(96, 106, 122))
    cv.rectangle([mid - 56, oy + 22, mid + 56, oy + 30], fill=(148, 158, 174))
    # The entablature throws a shadow strip, and the portico gains a
    # back wall a step darker than the sky, so the columns stand in a
    # real shaded porch instead of floating on the background.
    cv.rectangle([mid - 56, oy + 28, mid + 56, oy + 30], fill=(110, 120, 136))
    cv.rectangle([mid - 52, oy + 30, mid + 52, ground - 4], fill=(166, 175, 189))
    for pillar_k in range(4):
        colx = mid - 45 + pillar_k * 30
        cv.rectangle([colx - 5, oy + 30, colx + 5, ground], fill=(238, 242, 246),
                     outline=(88, 98, 114))
        cv.rectangle([colx - 7, oy + 28, colx + 7, oy + 30], fill=(190, 198, 210),
                     outline=(88, 98, 114))
    cv.rectangle([mid - 56, ground - 4, mid + 56, ground], fill=(148, 158, 174))
    # Framed windows in the two open bays beside the door — one warm
    # and lit from inside, one dark — each split by a centre mullion.
    for wx, tone in ((mid - 35, (255, 196, 92)), (mid + 25, (52, 60, 74))):
        cv.rectangle([wx, oy + 32, wx + 10, oy + 39], fill=tone,
                     outline=(88, 98, 114))
        cv.line([(wx + 5, oy + 32), (wx + 5, oy + 39)], fill=(88, 98, 114),
                width=1)
    cv.rectangle([mid - 7, ground - 16, mid + 7, ground - 4], fill=(84, 64, 38))
    # Two entrance steps before the door, widening as they come down.
    cv.rectangle([mid - 15, ground - 4, mid + 15, ground - 2], fill=(160, 170, 184))
    cv.rectangle([mid - 19, ground - 2, mid + 19, ground], fill=(128, 138, 152))
    cv.rectangle([mid - 62, ground, mid + 62, ground + 3], fill=(128, 138, 152))
    # The gavel caught mid-swing: banded head, handle, sound block, motion arcs.
    gav_x, gav_y = ox + 138, oy + 12
    cv.rectangle([gav_x, gav_y, gav_x + 32, gav_y + 12], fill=(122, 74, 30))
    cv.rectangle([gav_x + 3, gav_y, gav_x + 7, gav_y + 12], fill=(212, 168, 84))
    cv.rectangle([gav_x + 25, gav_y, gav_x + 29, gav_y + 12], fill=(212, 168, 84))
    cv.arc([gav_x - 10, gav_y - 4, gav_x + 8, gav_y + 16], 200, 320, fill=(122, 74, 30), width=2)
    cv.line([(gav_x + 28, gav_y + 11), (gav_x + 44, gav_y + 25)], fill=(122, 74, 30), width=5)
    # The sound block sits on the ground line under the handle's end:
    # ground shadow, a short cylinder body, a lit top face where the
    # handle tip lands, short impact ticks at the contact point.
    cv.ellipse([gav_x + 26, gav_y + 31, gav_x + 60, gav_y + 34], fill=(122, 116, 102))
    cv.rectangle([gav_x + 29, gav_y + 27, gav_x + 57, gav_y + 32], fill=(146, 108, 66))
    cv.ellipse([gav_x + 29, gav_y + 25, gav_x + 57, gav_y + 30], fill=(176, 134, 88))
    for tick_x, tick_y in ((gav_x + 36, gav_y + 17), (gav_x + 45, gav_y + 15), (gav_x + 54, gav_y + 18)):
        cv.line([(gav_x + 44, gav_y + 23), (tick_x, tick_y)], fill=(110, 66, 26), width=2)
    # The phone and its betting slip: stake line, two odds rows, PLACE button.
    ph_x, ph_y = ox + 204, oy + 20
    cv.rounded_rectangle([ph_x, ph_y, ph_x + 38, ph_y + 32], radius=4, fill=(30, 30, 36))
    cv.rectangle([ph_x + 3, ph_y + 3, ph_x + 35, ph_y + 29], fill=(255, 255, 255))
    cv.text((ph_x + 6, ph_y + 4), 'BET $', font=typeface('sansB', 8), fill=SOOT)
    for k in range(2):
        cv.rectangle([ph_x + 6, ph_y + 14 + k * 5, ph_x + 20, ph_y + 17 + k * 5], fill=(196, 200, 206))
        cv.rectangle([ph_x + 24, ph_y + 14 + k * 5, ph_x + 32, ph_y + 17 + k * 5], fill=(240, 190, 90))
    cv.rectangle([ph_x + 6, ph_y + 24, ph_x + 32, ph_y + 28], fill=(46, 125, 50))
def art_ohio(cv, ox, oy, ow, oh):
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(210, 220, 232))
    ground = oy + oh - 8
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(140, 130, 110))
    # The ballot box: side handles, a ballot halfway into the slot, a wax seal.
    box_x, box_y = ox + 16, oy + 18
    cv.rectangle([box_x, box_y, box_x + 66, box_y + 40], fill=(22, 41, 77))
    cv.polygon([(box_x - 4, box_y), (box_x + 33, box_y - 10), (box_x + 70, box_y)], fill=(16, 30, 58))
    cv.rectangle([box_x + 18, box_y - 9, box_x + 48, box_y - 5], fill=(10, 18, 36))
    # A cast ballot leans at the box's top-left face — lid and slot sit
    # under the number disc and grade chip by layout, so the ballot
    # you can see lives here, fully clear of both.
    cv.polygon([(box_x + 6, box_y + 1), (box_x + 20, box_y), (box_x + 22, box_y + 12), (box_x + 8, box_y + 13)],
               fill=(255, 255, 250), outline=(150, 140, 120))
    cv.line([(box_x + 10, box_y + 6), (box_x + 13, box_y + 9), (box_x + 18, box_y + 3)],
            fill=(46, 125, 50), width=2)
    cv.rectangle([box_x - 6, box_y + 14, box_x, box_y + 26], fill=(16, 30, 58))
    cv.rectangle([box_x + 66, box_y + 14, box_x + 72, box_y + 26], fill=(16, 30, 58))
    cv.text((box_x + 14, box_y + 12), 'VOTE', font=typeface('sansB', 12), fill=SNOW)
    cv.text((box_x + 12, box_y + 26), 'DISTRICT 44', font=typeface('sansB', 7), fill=HONEY)
    cv.line([(box_x + 40, box_y + 4), (box_x + 58, box_y + 14)], fill=BRICKRED, width=2)
    cv.ellipse([box_x + 56, box_y + 12, box_x + 66, box_y + 22], fill=BRICKRED)
    cv.ellipse([box_x + 59, box_y + 15, box_x + 63, box_y + 19], fill=(216, 92, 74))
    # Ballots fanned out (kept inside the scene).
    for k, (fx, fy, _tilt) in enumerate(((96, 14, -8), (112, 8, 0), (128, 14, 8))):
        cv.rectangle([ox + fx, oy + fy, ox + fx + 30, oy + fy + 40], fill=(255, 255, 250),
                     outline=(150, 140, 120))
        cv.line([(ox + fx + 5, oy + fy + 8), (ox + fx + 25, oy + fy + 8)], fill=(90, 90, 90), width=1)
        cv.line([(ox + fx + 5, oy + fy + 16), (ox + fx + 25, oy + fy + 16)], fill=(90, 90, 90), width=1)
        cv.rectangle([ox + fx + 5, oy + fy + 24, ox + fx + 13, oy + fy + 32], outline=(46, 125, 50), width=2)
        cv.line([(ox + fx + 6, oy + fy + 28), (ox + fx + 9, oy + fy + 31), (ox + fx + 12, oy + fy + 25)],
                fill=(46, 125, 50), width=2)
    # A magnifying glass over the ballots: ring and handle sit fully
    # inside the scene (the old spot ran the handle off the bottom edge).
    mag_x, mag_y, mag_r = ox + 166, oy + 23, 16
    cv.ellipse([mag_x - mag_r, mag_y - mag_r, mag_x + mag_r, mag_y + mag_r], outline=DARKNAVY, width=4)
    cv.ellipse([mag_x - mag_r, mag_y - mag_r, mag_x + mag_r, mag_y + mag_r], outline=SNOW, width=1)
    cv.line([(mag_x + mag_r - 5, mag_y + mag_r - 5), (mag_x + mag_r + 6, mag_y + mag_r + 6)], fill=DARKNAVY, width=5)
    # Loose ballots scattered on the ground, right of the box, clear of its text.
    for sx in (ox + 92, ox + 140, ox + 198):
        cv.rectangle([sx, ground - 10, sx + 34, ground + 1], fill=(255, 255, 250), outline=(150, 140, 120))
        cv.line([(sx + 5, ground - 5), (sx + 29, ground - 5)], fill=(90, 90, 90), width=1)
def art_hero_mall(cv, ox, oy, ow, oh):
    # Night over Obolon: deep navy sky, a glass mall burning at its roof.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(10 + 18 * t), int(18 + 24 * t), int(40 + 36 * t)))
    stars = random.Random(7)
    for _s in range(40):
        sx, sy = ox + stars.randint(2, ow - 3), oy + stars.randint(2, int(oh * 0.45))
        cv.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 244, 200))
    # The moon hangs clear of the drone.
    cv.ellipse([ox + ow - 52, oy + 10, ox + ow - 24, oy + 38], fill=(246, 239, 206))
    cv.ellipse([ox + ow - 45, oy + 17, ox + ow - 35, oy + 27], fill=(226, 216, 176))
    street = oy + oh - 16  # street line
    # A neighbour block on the right, dark windows.
    cv.rectangle([ox + ow - 62, street - 58, ox + ow - 8, street], fill=(24, 26, 38))
    for rr in range(3):
        for cc in range(3):
            wx, wy = ox + ow - 56 + cc * 16, street - 52 + rr * 16
            cv.rectangle([wx, wy, wx + 9, wy + 8],
                         fill=(255, 200, 110) if (rr * 3 + cc) % 3 == 0 else (40, 44, 56))
    # A lighter band caps the neighbour block so its roofline reads.
    cv.rectangle([ox + ow - 62, street - 60, ox + ow - 8, street - 58], fill=(40, 44, 56))
    # The Oasis mall itself: glass box, floor bands, windows lit one by one.
    mall_l, mall_r, top = ox + 14, ox + ow - 70, street - 96
    cv.rectangle([mall_l, top, mall_r, street], fill=(28, 32, 44))
    cv.rectangle([mall_l, top, mall_r, top + 12], fill=(16, 20, 32))
    cv.text((mall_l + (mall_r - mall_l) // 2 - 16, top + 1), 'OASIS', font=typeface('sansB', 10),
            fill=SNOW)
    # A warm strip under the sign makes the name read as lit lettering.
    cv.rectangle([mall_l + (mall_r - mall_l) // 2 - 16, top + 11,
                  mall_l + (mall_r - mall_l) // 2 + 16, top + 12], fill=(255, 200, 110))
    chance = random.Random(5)
    for rr in range(4):
        for cc in range(10):
            wx = mall_l + 6 + cc * 17
            wy = top + 18 + rr * 19
            pick = chance.random()
            tone = (255, 200, 110) if pick < 0.55 else ((200, 150, 80) if pick < 0.8 else (40, 44, 56))
            cv.rectangle([wx, wy, wx + 11, wy + 10], fill=tone)
            # A slim mullion splits each lit pane so the grid reads one window at a time.
            cv.line([(wx + 5, wy), (wx + 5, wy + 10)], fill=(60, 66, 80), width=1)
    for band_y in (top + 16, top + 35, top + 54, top + 73):
        cv.line([(mall_l, band_y), (mall_r, band_y)], fill=(60, 66, 80), width=1)
    # Slim vertical seams run down the glass between the window columns.
    for seam in range(9):
        sx = mall_l + 19 + seam * 17
        cv.line([(sx, top + 14), (sx, street - 1)], fill=(60, 66, 80), width=1)
    # Entrance canopy, warm glow spilling from the doors.
    cv.rectangle([mall_l + 88, street - 14, mall_l + 148, street - 8], fill=(70, 76, 90))
    cv.rectangle([mall_l + 102, street - 8, mall_l + 134, street], fill=(255, 200, 110))
    # A roof parapet, then fire: three tongues with white-hot cores.
    cv.rectangle([mall_l, top - 4, mall_r, top], fill=(20, 24, 34))
    # A pale coping catches light along the parapet top; a warm ember line
    # glows along it where the flames stand.
    cv.line([(mall_l, top - 4), (mall_r, top - 4)], fill=(96, 102, 116), width=1)
    cv.line([(mall_l + 20, top - 2), (mall_l + 120, top - 2)], fill=(150, 80, 40), width=1)
    for fx, fh in ((mall_l + 30, 18), (mall_l + 70, 24), (mall_l + 110, 15)):
        cv.ellipse([fx - 14, top - 6, fx + 14, top + 2], fill=(16, 14, 12))
        cv.polygon([(fx - 10, top - 2), (fx, top - 2 - fh), (fx + 10, top - 2),
                    (fx + 4, top + 2), (fx - 4, top + 2)], fill=(255, 122, 10))
        cv.polygon([(fx - 5, top - 2), (fx, top - 2 - fh + 6), (fx + 5, top - 2)],
                   fill=(255, 214, 64))
        cv.polygon([(fx - 2, top - 2), (fx, top - 2 - fh + 11), (fx + 2, top - 2)],
                   fill=(255, 244, 190))
    # Smoke climbs off the roof in two banks, toward the top edge.
    for sx, sy, sr in ((mall_l + 34, top - 28, 8), (mall_l + 56, top - 36, 10),
                       (mall_l + 82, top - 30, 9), (mall_l + 106, top - 26, 7)):
        cv.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(120, 120, 128))
    for sx, sy, sr in ((mall_l + 44, top - 44, 7), (mall_l + 70, top - 48, 8),
                       (mall_l + 94, top - 42, 6)):
        cv.ellipse([sx - sr, sy - sr + 2, sx + sr, sy + sr + 2], fill=(172, 172, 178))
    # A quadcopter drone, upper right, clear of the moon.
    qx, qy = ox + ow - 100, oy + 46
    for arm_x, arm_y in ((-13, -5), (13, -5), (-13, 5), (13, 5)):
        cv.line([(qx, qy), (qx + arm_x, qy + arm_y)], fill=(140, 140, 146), width=2)
        cv.ellipse([qx + arm_x - 7, qy + arm_y - 3, qx + arm_x + 7, qy + arm_y + 1],
                   fill=(172, 172, 178))
    cv.rectangle([qx - 9, qy - 4, qx + 9, qy + 4], fill=(110, 110, 118))
    cv.ellipse([qx - 4, qy + 4, qx + 4, qy + 11], fill=(148, 148, 156))
    cv.ellipse([qx - 2, qy + 6, qx + 2, qy + 10], fill=(30, 30, 36))
    # A red beacon on the body and a white nav light on the far arm.
    cv.ellipse([qx - 1, qy - 7, qx + 2, qy - 4], fill=(255, 60, 40))
    cv.point((qx - 13, qy - 5), fill=(255, 255, 255))
    # The street below: warm glow at the entrance, a metro sign before the mall.
    cv.rectangle([ox, street, ox + ow, oy + oh], fill=(18, 18, 24))
    cv.ellipse([mall_l + 88, street - 3, mall_l + 148, street + 6], fill=(255, 200, 110))
    # The door frame reads through the spilling light: one centre mullion.
    cv.line([(mall_l + 118, street - 8), (mall_l + 118, street)], fill=(70, 76, 90), width=1)
    cv.line([(ox + 22, street - 20), (ox + 22, street + 2)], fill=(130, 130, 130), width=2)
    cv.rectangle([ox + 14, street - 20, ox + 30, street - 4], fill=(30, 90, 180))
    cv.text((ox + 17, street - 19), 'M', font=typeface('sansB', 11), fill=SNOW)
    cv.rectangle([ox + 40, street + 2, ox + 78, street + 13], fill=(10, 10, 14))
    cv.line([(ox + 42, street + 5), (ox + 76, street + 5)], fill=(70, 70, 80), width=1)
    cv.line([(ox + 42, street + 9), (ox + 76, street + 9)], fill=(70, 70, 80), width=1)
def art_parliament(cv, ox, oy, ow, oh):
    # Night over New Delhi: a domed parliament, wings lit window by window.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(16 + 20 * t), int(26 + 24 * t), int(52 + 30 * t)))
    stars = random.Random(9)
    for _s in range(14):
        sx, sy = ox + stars.randint(2, ow - 3), oy + stars.randint(2, int(oh * 0.4))
        cv.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 244, 200))
    ground = oy + oh - 6
    mid = ox + ow // 2
    stone = (203, 170, 108)
    stone_hi = (232, 202, 142)
    stone_lo = (172, 140, 86)
    glow = (255, 216, 112)
    dimdark = (74, 66, 54)
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(18, 52, 36))
    # Wings with two window rows, lit in a fixed pattern.
    for left, right in ((ox + 8, mid - 34), (mid + 34, ox + ow - 8)):
        cv.rectangle([left, oy + 30, right, ground], fill=stone_lo)
        cv.rectangle([left, oy + 30, right, oy + 33], fill=stone_hi)
        for rr, wy in enumerate((oy + 36, oy + 43)):
            for k in range(4):
                winx = left + 6 + k * 12
                cv.rectangle([winx, wy, winx + 5, wy + 4],
                             fill=glow if (k + rr) % 3 != 2 else dimdark)
    # A darker plinth runs along the foot of both wings.
    cv.rectangle([ox + 8, ground - 2, mid - 34, ground], fill=stone_lo)
    cv.rectangle([mid + 34, ground - 2, ox + ow - 8, ground], fill=stone_lo)
    # The central block, the drum, the ribbed dome.
    cv.rectangle([mid - 34, oy + 22, mid + 34, ground], fill=stone)
    cv.rectangle([mid - 34, oy + 22, mid + 34, oy + 25], fill=stone_hi)
    cv.rectangle([mid - 13, oy + 12, mid + 13, oy + 20], fill=stone)
    for k, tone in enumerate((glow, dimdark, glow)):
        winx = mid - 9 + k * 7
        cv.rectangle([winx, oy + 14, winx + 4, oy + 19], fill=tone)
    cv.pieslice([mid - 18, oy + 0, mid + 18, oy + 14], 180, 360, fill=stone_hi)
    cv.line([(mid, oy + 1), (mid, oy + 12)], fill=stone_lo, width=1)
    cv.line([(mid - 12, oy + 8), (mid + 12, oy + 8)], fill=stone_lo, width=1)
    # A pediment and five columns, each with a shadowed right edge.
    cv.polygon([(mid - 34, oy + 22), (mid + 34, oy + 22), (mid, oy + 16)], fill=stone_hi)
    for shaft_k in range(5):
        colx = mid - 24 + shaft_k * 12
        cv.rectangle([colx - 2, oy + 24, colx + 2, ground - 4], fill=(240, 214, 152))
        cv.rectangle([colx + 1, oy + 24, colx + 2, ground - 4], fill=(166, 132, 78))
        cv.rectangle([colx - 3, oy + 22, colx + 3, oy + 24], fill=(240, 214, 152))
        cv.rectangle([colx - 3, ground - 6, colx + 3, ground - 4], fill=stone_lo)
    cv.rectangle([mid - 5, ground - 12, mid + 5, ground - 4], fill=(52, 40, 26))
    cv.rectangle([mid - 12, ground - 4, mid + 12, ground - 2], fill=stone_hi)
    cv.rectangle([mid - 16, ground - 2, mid + 16, ground], fill=stone_lo)
    # A small tricolour on a pole before the right wing.
    cv.line([(mid + 44, ground), (mid + 44, ground - 14)], fill=(216, 204, 168), width=2)
    for band_i, band_col in enumerate(((238, 138, 54), (240, 236, 224), (22, 118, 44))):
        cv.rectangle([mid + 45, ground - 14 + band_i * 2, mid + 57, ground - 12 + band_i * 2], fill=band_col)
def art_tanker_hormuz(cv, ox, oy, ow, oh):
    # Dusk in the Strait: a tanker burns midship, a mine waits in the water.
    cv.rectangle([ox, oy, ox + ow, oy + 32], fill=(198, 150, 110))
    cv.rectangle([ox, oy + 28, ox + ow, oy + 32], fill=(150, 104, 84))
    cv.rectangle([ox, oy + 32, ox + ow, oy + oh], fill=(22, 54, 88))
    for wy in (oy + 38, oy + 44):
        cv.arc([ox + 6, wy - 4, ox + 60, wy + 6], 0, 180, fill=(130, 185, 225), width=2)
        cv.arc([ox + 150, wy - 4, ox + 210, wy + 6], 0, 180, fill=(130, 185, 225), width=2)
    waterline = oy + oh - 6
    # The hull: long, raked bow to the right, black waterline band.
    cv.polygon([(ox + 10, waterline - 14), (ox + 200, waterline - 14), (ox + 228, waterline - 6),
                (ox + 224, waterline - 2), (ox + 14, waterline - 2)], fill=(178, 52, 44))
    cv.polygon([(ox + 12, waterline - 6), (ox + 226, waterline - 6), (ox + 224, waterline - 2),
                (ox + 14, waterline - 2)], fill=(30, 34, 44))
    cv.rectangle([ox + 14, waterline - 18, ox + 26, waterline - 14], fill=(120, 40, 36))
    cv.rectangle([ox + 30, waterline - 17, ox + 150, waterline - 15], fill=(196, 188, 176))
    for px in (ox + 60, ox + 100, ox + 140):
        cv.rectangle([px, waterline - 21, px + 2, waterline - 15], fill=(150, 142, 130))
    # The aft superstructure: white block, bridge windows, funnel with smoke.
    cv.rectangle([ox + 16, waterline - 30, ox + 44, waterline - 14], fill=(238, 234, 226))
    for k in range(3):
        cv.rectangle([ox + 20 + k * 8, waterline - 27, ox + 25 + k * 8, waterline - 23],
                     fill=(52, 60, 74))
    cv.rectangle([ox + 20, waterline - 38, ox + 30, waterline - 30], fill=(52, 56, 66))
    cv.rectangle([ox + 20, waterline - 38, ox + 30, waterline - 35], fill=(196, 60, 48))
    cv.ellipse([ox + 12, waterline - 44, ox + 22, waterline - 38], fill=(120, 120, 128))
    cv.ellipse([ox + 6, waterline - 48, ox + 15, waterline - 42], fill=(172, 172, 178))
    # Fire amidships: orange tongue, yellow heart, white core.
    fire_x = ox + 120
    cv.polygon([(fire_x - 9, waterline - 14), (fire_x, waterline - 32), (fire_x + 9, waterline - 14),
                (fire_x + 4, waterline - 10), (fire_x - 4, waterline - 10)], fill=(255, 122, 10))
    cv.polygon([(fire_x - 5, waterline - 14), (fire_x, waterline - 27), (fire_x + 5, waterline - 14)],
               fill=(255, 214, 64))
    cv.polygon([(fire_x - 2, waterline - 14), (fire_x, waterline - 22), (fire_x + 2, waterline - 14)],
               fill=(255, 244, 190))
    # Smoke drifts left off the fire, clear of badge and chip.
    cv.ellipse([fire_x - 18, waterline - 34, fire_x - 6, waterline - 24], fill=(120, 120, 128))
    cv.ellipse([fire_x - 30, waterline - 40, fire_x - 18, waterline - 30], fill=(172, 172, 178))
    # The mine: a spiked sphere half-submerged off the bow.
    mine_x, mine_y = ox + 205, waterline - 2
    for deg in range(0, 360, 45):
        inner, outer = 4, 7
        a = math.radians(deg)
        cv.line([(mine_x + inner * math.cos(a), mine_y + inner * math.sin(a)),
                 (mine_x + outer * math.cos(a), mine_y + outer * math.sin(a))],
                fill=(20, 20, 24), width=1)
    cv.ellipse([mine_x - 4, mine_y - 4, mine_x + 4, mine_y + 4], fill=(20, 20, 24))
    cv.arc([mine_x - 12, mine_y - 2, mine_x + 12, mine_y + 4], 0, 180, fill=(180, 220, 240), width=1)
def art_gaza_force(cv, ox, oy, ow, oh):
    # Dusty Rafah: a watchtower, an olive convoy truck, sandbags, distant tents.
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(226, 206, 170))
    cv.rectangle([ox, oy + 42, ox + ow, oy + oh], fill=(198, 170, 120))
    ground = oy + oh - 6
    # Distant tents line the right horizon.
    for tx in (ox + 186, ox + 206, ox + 226):
        cv.polygon([(tx, ground - 6), (tx + 8, ground - 14), (tx + 16, ground - 6)],
                   fill=(232, 230, 222))
    # The watchtower: four legs, a cabin with slit windows, a roof.
    tower_x = ox + 92
    for lx in (tower_x, tower_x + 24):
        cv.line([(lx, ground - 6), (lx + 4, oy + 30)], fill=(90, 70, 44), width=2)
        cv.line([(lx + 4, ground - 6), (lx, oy + 30)], fill=(90, 70, 44), width=2)
    # A tie bar braces the legs halfway down.
    cv.line([(tower_x + 2, oy + 40), (tower_x + 26, oy + 40)], fill=(90, 70, 44), width=1)
    cv.rectangle([tower_x - 2, oy + 18, tower_x + 26, oy + 30], fill=(120, 100, 70))
    cv.polygon([(tower_x - 4, oy + 18), (tower_x + 28, oy + 18), (tower_x + 12, oy + 12)],
               fill=(96, 80, 54))
    cv.rectangle([tower_x + 2, oy + 22, tower_x + 10, oy + 26], fill=(52, 60, 74))
    cv.rectangle([tower_x + 14, oy + 22, tower_x + 22, oy + 26], fill=(52, 60, 74))
    # The convoy truck: canvas-covered cargo bed, cab, windshield, wheels on the ground.
    cv.rectangle([ox + 150, oy + 26, ox + 205, oy + 40], fill=(96, 108, 66))
    cv.pieslice([ox + 150, oy + 18, ox + 205, oy + 30], 180, 360, fill=(120, 130, 84))
    # A seam down the canvas cover and a headlight on the cab.
    cv.line([(ox + 178, oy + 26), (ox + 178, oy + 40)], fill=(120, 130, 84), width=1)
    cv.ellipse([ox + 226, oy + 34, ox + 228, oy + 36], fill=(255, 220, 130))
    cv.rectangle([ox + 205, oy + 30, ox + 228, oy + 40], fill=(88, 100, 60))
    cv.rectangle([ox + 214, oy + 32, ox + 224, oy + 37], fill=(180, 210, 225))
    for wx in (ox + 160, ox + 190, ox + 216):
        cv.ellipse([wx - 4, oy + 38, wx + 4, oy + 46], fill=(24, 24, 28))
        cv.ellipse([wx - 1, oy + 41, wx + 1, oy + 43], fill=(120, 120, 120))
    # A sandbag line runs along the ground.
    for sx in range(ox + 8, ox + ow - 6, 14):
        cv.ellipse([sx, ground - 4, sx + 12, ground + 2], fill=(160, 132, 88))
def art_paris_pact(cv, ox, oy, ow, oh):
    # Dusk over Paris: the Eiffel Tower stands between French and Danish flags.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(70 + 60 * t), int(70 + 40 * t), int(120 + 20 * t)))
    ground = oy + oh - 6
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(60, 52, 60))
    # Rooftop silhouettes, a few windows lit.
    for rx, rw, rh in ((ox + 8, 42, 8), (ox + 150, 44, 10), (ox + 214, 26, 7)):
        cv.rectangle([rx, ground - rh, rx + rw, ground], fill=(44, 38, 48))
        cv.rectangle([rx + 6, ground - rh + 2, rx + 10, ground - rh + 5], fill=(255, 200, 110))
        cv.rectangle([rx + 14, ground - rh + 2, rx + 18, ground - rh + 5], fill=(255, 200, 110))
    # The tower itself: two tapering legs, two platforms, shaft, spire.
    tower_x = ox + 110
    iron = (48, 44, 58)  # dark iron of the tower
    cv.polygon([(tower_x - 24, ground), (tower_x - 8, oy + 20), (tower_x - 4, oy + 20), (tower_x - 14, ground)],
               fill=iron)
    cv.polygon([(tower_x + 14, ground), (tower_x + 4, oy + 20), (tower_x + 8, oy + 20), (tower_x + 24, ground)],
               fill=iron)
    cv.line([(tower_x - 18, ground - 8), (tower_x + 18, ground - 8)], fill=(30, 28, 38), width=1)
    cv.line([(tower_x - 12, ground - 16), (tower_x + 12, ground - 16)], fill=(30, 28, 38), width=1)
    # Cross-bracing fills the open arch between the legs.
    cv.line([(tower_x - 14, ground), (tower_x + 10, oy + 33)], fill=(30, 28, 38), width=1)
    cv.line([(tower_x + 14, ground), (tower_x - 10, oy + 33)], fill=(30, 28, 38), width=1)
    cv.rectangle([tower_x - 14, oy + 30, tower_x + 14, oy + 33], fill=iron)
    cv.rectangle([tower_x - 9, oy + 18, tower_x + 9, oy + 21], fill=iron)
    cv.polygon([(tower_x - 6, oy + 18), (tower_x + 6, oy + 18), (tower_x + 2, oy + 6), (tower_x - 2, oy + 6)],
               fill=iron)
    cv.line([(tower_x, oy + 6), (tower_x, oy + 2)], fill=iron, width=2)
    cv.ellipse([tower_x - 1, oy + 1, tower_x + 1, oy + 3], fill=(255, 214, 110))
    for dot_x, dot_y in ((-10, 31), (10, 31), (0, 19)):
        cv.ellipse([tower_x + dot_x - 1, oy + dot_y - 1, tower_x + dot_x + 1, oy + dot_y + 1],
                   fill=(255, 214, 110))
    # The French flag: blue-white-red vertical bands.
    cv.line([(ox + 170, ground), (ox + 170, oy + 22)], fill=(200, 200, 200), width=2)
    for k, tone in enumerate(((0, 85, 164), (255, 255, 255), (239, 65, 53))):
        cv.rectangle([ox + 171 + k * 4, oy + 22, ox + 174 + k * 4, oy + 29], fill=tone)
    # The Danish flag: red field, white cross.
    cv.line([(ox + 196, ground), (ox + 196, oy + 22)], fill=(200, 200, 200), width=2)
    cv.rectangle([ox + 197, oy + 22, ox + 209, oy + 29], fill=(200, 16, 46))
    cv.rectangle([ox + 201, oy + 22, ox + 203, oy + 29], fill=(255, 255, 255))
    cv.rectangle([ox + 197, oy + 24, ox + 209, oy + 26], fill=(255, 255, 255))
def art_embassy(cv, ox, oy, ow, oh):
    # The German embassy in Kyiv: a stone facade, columns, a black-red-gold
    # flag, a scorched wall and a cracked window where the drone struck.
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(216, 222, 230))
    ground = oy + oh - 6
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(140, 132, 118))
    # The facade, its cornice, its pediment.
    cv.rectangle([ox + 40, oy + 18, ox + 200, ground], fill=(232, 222, 198))
    cv.rectangle([ox + 40, oy + 18, ox + 200, oy + 21], fill=(198, 186, 148))
    cv.polygon([(ox + 92, oy + 18), (ox + 148, oy + 18), (ox + 120, oy + 8)],
               fill=(198, 186, 148))
    # A round medallion set into the pediment.
    cv.ellipse([ox + 117, oy + 12, ox + 123, oy + 17], fill=(172, 164, 148))
    cv.point((ox + 120, oy + 14), fill=(232, 222, 198))
    # Quoins alternate light and dark down both facade corners; a darker
    # plinth runs along the foot of the wall.
    for qy in range(oy + 21, ground - 3, 6):
        tone = (198, 186, 148) if ((qy - oy) // 6) % 2 == 0 else (232, 222, 198)
        cv.rectangle([ox + 40, qy, ox + 44, qy + 3], fill=tone)
        cv.rectangle([ox + 196, qy, ox + 200, qy + 3], fill=tone)
    cv.rectangle([ox + 40, ground - 2, ox + 200, ground], fill=(172, 164, 148))
    # A scorch smudge on the left wall, a cracked window beneath it.
    cv.ellipse([ox + 48, oy + 26, ox + 72, oy + 36], fill=(52, 46, 40))
    cv.rectangle([ox + 54, oy + 30, ox + 64, oy + 38], fill=(24, 22, 22),
                 outline=(120, 112, 100))
    cv.line([(ox + 55, oy + 31), (ox + 63, oy + 37)], fill=(168, 164, 150), width=1)
    cv.line([(ox + 63, oy + 31), (ox + 57, oy + 38)], fill=(168, 164, 150), width=1)
    # Windows on the two wings, a few of them lit.
    for wx in (ox + 78, ox + 158, ox + 176):
        cv.rectangle([wx, oy + 26, wx + 8, oy + 32],
                     fill=(255, 200, 110) if wx == ox + 158 else (88, 108, 138),
                     outline=(172, 164, 148))
        cv.line([(wx + 4, oy + 26), (wx + 4, oy + 32)], fill=(172, 164, 148), width=1)
    for wx in (ox + 78, ox + 158, ox + 176):
        cv.rectangle([wx, oy + 38, wx + 8, oy + 44], fill=(88, 108, 138),
                     outline=(172, 164, 148))
        cv.line([(wx + 4, oy + 38), (wx + 4, oy + 44)], fill=(172, 164, 148), width=1)
    # Four columns, a dark doorway, steps.
    for post_k in range(4):
        colx = ox + 98 + post_k * 14
        cv.rectangle([colx - 3, oy + 24, colx + 3, ground - 4], fill=(250, 246, 236))
        cv.rectangle([colx + 2, oy + 24, colx + 3, ground - 4], fill=(172, 164, 148))
        cv.rectangle([colx - 4, oy + 22, colx + 4, oy + 24], fill=(250, 246, 236))
        cv.rectangle([colx - 4, ground - 6, colx + 4, ground - 4], fill=(198, 186, 148))
    cv.rectangle([ox + 114, ground - 12, ox + 126, ground - 4], fill=(52, 40, 26))
    cv.line([(ox + 120, ground - 12), (ox + 120, ground - 4)], fill=(198, 186, 148), width=1)
    cv.rectangle([ox + 108, ground - 4, ox + 132, ground - 2], fill=(198, 186, 148))
    cv.rectangle([ox + 104, ground - 2, ox + 136, ground], fill=(172, 164, 148))
    # A German flag on a pole at the right, below the badge zone.
    cv.line([(ox + 212, ground), (ox + 212, oy + 24)], fill=(130, 130, 130), width=2)
    cv.ellipse([ox + 211, oy + 22, ox + 213, oy + 24], fill=(255, 206, 0))
    for band_i, band_col in enumerate(((0, 0, 0), (221, 0, 0), (255, 206, 0))):
        cv.rectangle([ox + 213, oy + 24 + band_i * 2, ox + 229, oy + 25 + band_i * 2], fill=band_col)
def art_riyadh_tower(cv, ox, oy, ow, oh):
    # Night over Riyadh: a glass tower, a debris streak falling to its crown.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(16 + 14 * t), int(20 + 16 * t), int(38 + 22 * t)))
    stars = random.Random(13)
    for _s in range(16):
        sx, sy = ox + stars.randint(2, ow - 3), oy + stars.randint(2, int(oh * 0.4))
        cv.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 244, 200))
    ground = oy + oh - 6
    cv.rectangle([ox, ground, ox + ow, oy + oh], fill=(22, 22, 30))
    # A shorter tower on the left.
    cv.rectangle([ox + 24, oy + 18, ox + 56, ground], fill=(44, 52, 74))
    cv.rectangle([ox + 24, oy + 16, ox + 56, oy + 18], fill=(60, 68, 92))
    for rr in range(3):
        for cc in range(3):
            wx, wy = ox + 28 + cc * 9, oy + 22 + rr * 8
            cv.rectangle([wx, wy, wx + 5, wy + 4],
                         fill=(255, 200, 110) if (rr + cc) % 3 == 0 else (30, 36, 52))
    # The Olaya tower itself: glass slab, window grid, lit crown.
    cv.rectangle([ox + 120, oy + 6, ox + 168, ground], fill=(52, 62, 86))
    chance = random.Random(17)
    for rr in range(6):
        for cc in range(5):
            wx, wy = ox + 124 + cc * 9, oy + 12 + rr * 6
            pick = chance.random()
            cv.rectangle([wx, wy, wx + 6, wy + 4],
                         fill=(255, 200, 110) if pick < 0.5 else (30, 36, 52))
    # Slim vertical seams run down the glass between the window columns,
    # and a warm line ties the three lit crown blocks together.
    for seam in range(4):
        sx = ox + 131 + seam * 9
        cv.line([(sx, oy + 10), (sx, ground - 1)], fill=(30, 36, 52), width=1)
    cv.line([(ox + 120, oy + 9), (ox + 168, oy + 9)], fill=(255, 214, 110), width=1)
    for k in range(3):
        cv.rectangle([ox + 128 + k * 12, oy + 6, ox + 136 + k * 12, oy + 9],
                     fill=(255, 214, 110))
    # A fire glow at the tower's top corner.
    cv.ellipse([ox + 156, oy + 8, ox + 170, oy + 16], fill=(255, 122, 10))
    cv.polygon([(ox + 159, oy + 12), (ox + 163, oy + 4), (ox + 167, oy + 12)],
               fill=(255, 214, 64))
    # The debris streak: glowing dots falling from the upper right to the crown.
    for k, (dx, dy) in enumerate(((200, 26), (192, 23), (184, 20), (176, 17), (168, 14))):
        cv.ellipse([ox + dx - 2, oy + dy - 2, ox + dx + 2, oy + dy + 2],
                   fill=(255, 214, 64) if k % 2 == 0 else (255, 122, 10))
    cv.line([(ox + 200, oy + 26), (ox + 168, oy + 14)], fill=(150, 140, 130), width=1)
    # A warm street glow at the tower's foot.
    cv.ellipse([ox + 110, ground - 3, ox + 178, ground + 4], fill=(255, 200, 110))
def art_jet(cv, ox, oy, ow, oh):
    # The Zhuhai sky: a light stealth fighter on afterburner over a ridge.
    for row in range(oh):
        t = row / max(oh - 1, 1)
        cv.line([(ox, oy + row), (ox + ow, oy + row)],
                fill=(int(140 + 60 * t), int(180 + 40 * t), int(220 + 20 * t)))
    # Clouds kept left and centre, so the badge zone stays clean sky.
    for cx, cy, cr in ((ox + 30, oy + 8, 12), (ox + 110, oy + 6, 10), (ox + 60, oy + 40, 9)):
        cv.ellipse([cx - cr, cy - cr // 2, cx + cr, cy + cr // 2],
                   fill=(240, 244, 248))
    # A ridge along the bottom, grounding the sky.
    cv.polygon([(ox, oy + 46), (ox + 60, oy + 38), (ox + 130, oy + 46), (ox + 190, oy + 40),
                (ox + ow, oy + 46), (ox + ow, oy + oh), (ox, oy + oh)], fill=(70, 90, 120))
    ground = oy + oh - 6
    # The fighter, nose to the right: fuselage, bubble canopy, delta wing, twin fins.
    jet_x, jet_y = ox + 120, oy + 22
    hull = (148, 160, 176)
    shade = (96, 108, 126)
    cv.line([(jet_x - 84, jet_y + 1), (ox + 8, jet_y + 5)], fill=(255, 255, 255), width=1)
    cv.polygon([(jet_x - 84, jet_y), (jet_x - 70, jet_y - 2), (jet_x - 70, jet_y + 3)],
               fill=(255, 150, 60))
    cv.polygon([(jet_x - 80, jet_y), (jet_x - 70, jet_y - 1), (jet_x - 70, jet_y + 2)],
               fill=(255, 214, 120))
    cv.ellipse([jet_x - 72, jet_y - 2, jet_x - 66, jet_y + 3], fill=(40, 46, 58))
    cv.polygon([(jet_x - 70, jet_y + 2), (jet_x - 58, jet_y - 4), (jet_x - 20, jet_y - 6),
                (jet_x + 30, jet_y - 4), (jet_x + 62, jet_y), (jet_x + 30, jet_y + 4),
                (jet_x - 20, jet_y + 6), (jet_x - 58, jet_y + 4)], fill=hull)
    cv.ellipse([jet_x + 18, jet_y - 6, jet_x + 38, jet_y + 0], fill=(52, 84, 110))
    cv.line([(jet_x + 22, jet_y - 4), (jet_x + 34, jet_y - 1)], fill=(210, 228, 240), width=1)
    cv.polygon([(jet_x - 10, jet_y + 4), (jet_x + 8, jet_y + 18), (jet_x + 22, jet_y + 18),
                (jet_x + 6, jet_y + 4)], fill=shade)
    cv.polygon([(jet_x + 38, jet_y - 4), (jet_x + 46, jet_y - 14), (jet_x + 52, jet_y - 14),
                (jet_x + 50, jet_y - 2)], fill=shade)
    cv.polygon([(jet_x + 44, jet_y + 2), (jet_x + 56, jet_y + 10), (jet_x + 60, jet_y + 10),
                (jet_x + 52, jet_y + 2)], fill=shade)
def art_canada(cv, ox, oy, ow, oh):
    # Snowy Ottawa: the Peace Tower, a maple flag, two pines.
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(200, 214, 228))
    cv.rectangle([ox, oy + 40, ox + ow, oy + oh], fill=(240, 244, 248))
    ground = oy + oh - 6
    # A distant ridge with snow-capped peaks and a dark treeline along its
    # foot, behind the tower and the pines, in the scene's own cold palette.
    cv.polygon([(ox, oy + 40), (ox + 55, oy + 24), (ox + 95, oy + 34), (ox + 150, oy + 24),
                (ox + 185, oy + 36), (ox + 215, oy + 27), (ox + ow, oy + 40)],
               fill=(170, 190, 210))
    for pkx, pky in ((55, 24), (150, 24), (215, 27)):
        cv.polygon([(ox + pkx, oy + pky), (ox + pkx - 6, oy + pky + 6),
                    (ox + pkx, oy + pky + 4), (ox + pkx + 6, oy + pky + 6)],
                   fill=(240, 244, 248))
    for tx in range(ox + 10, ox + ow - 6, 12):
        cv.polygon([(tx - 3, oy + 40), (tx, oy + 34), (tx + 3, oy + 40)], fill=(40, 100, 60))
    # Pines stand flanking the tower.
    for px in (ox + 30, ox + 205):
        cv.rectangle([px - 2, ground - 8, px + 2, ground], fill=(90, 60, 30))
        for ty, tw in ((ground - 26, 22), (ground - 20, 18), (ground - 14, 13)):
            cv.polygon([(px - tw // 2, ty + 8), (px, ty), (px + tw // 2, ty + 8)],
                       fill=(30, 90, 50))
            # A pale dusting of snow along each tier.
            cv.line([(px - tw // 3, ty + 6), (px + tw // 3, ty + 6)], fill=(240, 244, 248), width=1)
    # The Peace Tower: shaft, clock face with hands, spire.
    tower_x = ox + 120
    cv.rectangle([tower_x - 12, oy + 12, tower_x + 12, ground], fill=(196, 178, 148))
    cv.rectangle([tower_x - 12, oy + 12, tower_x + 12, oy + 15], fill=(168, 150, 116))
    # A string course above the small windows and a plinth at the foot.
    cv.line([(tower_x - 12, oy + 34), (tower_x + 12, oy + 34)], fill=(168, 150, 116), width=1)
    cv.rectangle([tower_x - 12, ground - 2, tower_x + 12, ground], fill=(168, 150, 116))
    cv.polygon([(tower_x - 13, oy + 12), (tower_x + 13, oy + 12), (tower_x, oy + 0)], fill=(52, 62, 86))
    cv.ellipse([tower_x - 1, oy - 1, tower_x + 1, oy + 1], fill=(255, 214, 110))
    cv.ellipse([tower_x - 8, oy + 16, tower_x + 8, oy + 32], fill=(246, 240, 220),
               outline=(88, 88, 88), width=1)
    cv.line([(tower_x, oy + 24), (tower_x, oy + 19)], fill=SOOT, width=2)
    cv.line([(tower_x, oy + 24), (tower_x + 4, oy + 26)], fill=SOOT, width=2)
    for wy in (oy + 36, oy + 42):
        cv.rectangle([tower_x - 3, wy, tower_x + 3, wy + 4], fill=(74, 66, 54))
    cv.rectangle([tower_x - 5, ground - 8, tower_x + 5, ground], fill=(80, 62, 48))
    # A Canadian flag on a pole beside the tower.
    cv.line([(tower_x + 22, ground), (tower_x + 22, oy + 26)], fill=(130, 130, 130), width=2)
    cv.rectangle([tower_x + 23, oy + 26, tower_x + 27, oy + 33], fill=(200, 16, 46))
    cv.rectangle([tower_x + 27, oy + 26, tower_x + 35, oy + 33], fill=(255, 255, 255))
    cv.rectangle([tower_x + 35, oy + 26, tower_x + 39, oy + 33], fill=(200, 16, 46))
    cv.polygon([(tower_x + 31, oy + 27), (tower_x + 29, oy + 30), (tower_x + 30, oy + 32),
                (tower_x + 31, oy + 30), (tower_x + 32, oy + 32), (tower_x + 33, oy + 30)],
               fill=(200, 16, 46))
    # Snowflakes drift down.
    for sx, sy in ((ox + 60, oy + 10), (ox + 170, oy + 14), (ox + 90, oy + 6), (ox + 220, oy + 30)):
        cv.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 255, 255))
def art_tents(cv, ox, oy, ow, oh):
    # A Gaza storm: rows of tents in mud, one collapsed, flood water rising.
    cv.rectangle([ox, oy, ox + ow, oy + oh], fill=(150, 156, 168))
    for k in range(14):
        rx = ox + 6 + k * 17
        cv.line([(rx, oy + 4), (rx - 4, oy + 18)], fill=(200, 210, 225), width=1)
    ground = oy + oh - 6
    cv.rectangle([ox, oy + 38, ox + ow, oy + oh], fill=(120, 100, 74))
    cv.rectangle([ox, oy + 46, ox + ow, oy + oh], fill=(70, 110, 140))
    cv.arc([ox + 10, oy + 44, ox + 60, oy + 52], 0, 180, fill=(180, 220, 240), width=2)
    cv.arc([ox + 150, oy + 44, ox + 210, oy + 52], 0, 180, fill=(180, 220, 240), width=2)
    # The back row of A-frame tents.
    for tx in (ox + 30, ox + 110, ox + 190):
        cv.polygon([(tx, oy + 38), (tx + 17, oy + 22), (tx + 34, oy + 38)],
                   fill=(232, 230, 222))
        cv.polygon([(tx + 17, oy + 22), (tx + 34, oy + 38), (tx + 17, oy + 38)],
                   fill=(200, 196, 186))
        cv.polygon([(tx + 13, oy + 38), (tx + 17, oy + 30), (tx + 21, oy + 38)],
                   fill=(120, 110, 96))
    # The front row, bigger.
    for tx in (ox + 70, ox + 150):
        cv.polygon([(tx, oy + 46), (tx + 20, oy + 28), (tx + 40, oy + 46)],
                   fill=(240, 238, 230))
        cv.polygon([(tx + 20, oy + 28), (tx + 40, oy + 46), (tx + 20, oy + 46)],
                   fill=(206, 202, 192))
        cv.polygon([(tx + 15, oy + 46), (tx + 20, oy + 36), (tx + 25, oy + 46)],
                   fill=(120, 110, 96))
    # One collapsed tent sags low on the right.
    cv.polygon([(ox + 200, oy + 46), (ox + 208, oy + 40), (ox + 216, oy + 44),
                (ox + 226, oy + 41), (ox + 235, oy + 46)], fill=(200, 196, 186))
    cv.line([(ox + 216, oy + 44), (ox + 222, oy + 34)], fill=(120, 110, 96), width=2)
    # Puddles shine on the mud.
    cv.ellipse([ox + 96, oy + 42, ox + 116, oy + 46], fill=(150, 190, 220))
    cv.ellipse([ox + 180, oy + 42, ox + 196, oy + 45], fill=(150, 190, 220))
ARTWORK = {
    'hero': art_hero, 'alaska': art_alaska, 'climate': art_climate,
    'capitol': art_capitol, 'lebanon': art_lebanon, 'ukraine': art_ukraine,
    'mexico': art_mexico, 'caliquake': art_caliquake,
    'slopaganda': art_slopaganda, 'bbc': art_bbc, 'ecoduct': art_ecoduct,
    'kalshi': art_kalshi, 'ohio': art_ohio,
    'hero_mall': art_hero_mall, 'parliament': art_parliament,
    'tanker_hormuz': art_tanker_hormuz, 'gaza_force': art_gaza_force,
    'paris_pact': art_paris_pact, 'embassy': art_embassy,
    'riyadh_tower': art_riyadh_tower, 'jet': art_jet,
    'canada': art_canada, 'tents': art_tents}
# ~~~ world map ~~~
# Rough continent shapes, each one a list of (lon, lat) points.
AM_NORTH = [(-168, 66), (-145, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-78, 71),
            (-68, 58), (-55, 52), (-60, 46), (-70, 44), (-76, 36), (-81, 31), (-84, 30),
            (-90, 21), (-97, 16), (-92, 14), (-86, 12), (-83, 9), (-79, 9), (-90, 14),
            (-97, 16), (-105, 20), (-110, 23), (-114, 29), (-120, 34), (-124, 40),
            (-124, 48), (-135, 58), (-150, 60), (-162, 58), (-168, 66)]
AM_SOUTH = [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-70, -18), (-70, -23),
            (-70, -30), (-72, -37), (-73, -44), (-74, -52), (-68, -55), (-65, -45),
            (-62, -38), (-58, -34), (-52, -32), (-48, -27), (-41, -22), (-38, -15),
            (-35, -8), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-60, 8), (-68, 11),
            (-75, 11), (-79, 9)]
AFRICA = [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11), (-12, 8),
          (-8, 4), (-4, 5), (2, 6), (6, 4), (9, 4), (9, -1), (12, -5), (13, -10),
          (12, -17), (15, -27), (19, -34), (26, -34), (32, -28), (35, -24), (40, -15),
          (40, -10), (42, -4), (46, -1), (51, 2), (51, 10), (44, 11), (40, 15),
          (38, 18), (37, 22), (34, 27), (32, 31), (25, 32), (19, 33), (11, 34),
          (10, 37), (0, 36), (-6, 35)]
EURASIA = [(-10, 36), (-9, 43), (-4, 48), (1, 51), (7, 54), (10, 59), (6, 62), (14, 67),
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
OCEANIA = [(113, -22), (114, -30), (115, -34), (118, -35), (124, -33), (129, -32),
           (132, -32), (135, -35), (138, -35), (140, -38), (144, -38), (147, -39),
           (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
           (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
           (122, -17), (118, -20), (114, -22), (113, -22)]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-2, 50), (-5, 50)]
def paint_world_map(cv, mx, my, mw, mh):
    cv.rectangle([mx, my, mx + mw, my + mh], fill=SEAWATER)
    # The graticule lines.
    for lng in range(-150, 181, 30):
        grid_x = mx + (lng + 170) / 360 * mw
        cv.line([(grid_x, my), (grid_x, my + mh)], fill=(185, 210, 224), width=1)
    for lat_v in (-30, 0, 30, 60):
        grid_y = my + (75 - lat_v) / 130 * mh
        cv.line([(mx, grid_y), (mx + mw, grid_y)], fill=(185, 210, 224), width=1)
    def project_xy(lon, lat):
        px = mx + (lon + 170) / 360 * mw
        py = my + (75 - lat) / 130 * mh
        return (px, py)
    for shape in (AM_NORTH, AM_SOUTH, AFRICA, EURASIA, OCEANIA, BRITAIN):
        corners = [project_xy(lon, lat) for lon, lat in shape]
        cv.polygon(corners, fill=DRYLAND, outline=SHORELINE)
    # The pins go on next.
    pin_face = typeface('sansB', 8)
    for num, label, lon, lat, off_x, off_y in MAP_MARKS:
        pin_x, pin_y = project_xy(lon, lat)
        cv.ellipse([pin_x - 2, pin_y - 2, pin_x + 2, pin_y + 2], fill=DARKNAVY)
        tag_x, tag_y = pin_x + off_x, pin_y + off_y
        cv.line([(pin_x, pin_y), (tag_x, tag_y)], fill=DARKNAVY, width=1)
        cv.ellipse([tag_x - 8, tag_y - 8, tag_x + 8, tag_y + 8], fill=DARKNAVY, outline=SNOW, width=1)
        mark = str(num)
        wide = cv.textlength(mark, font=pin_face)
        cv.text((tag_x - wide / 2, tag_y - 5), mark, font=pin_face, fill=SNOW)
# ~~~ page layout ~~~
def paint_top_bar(cv):
    cv.rectangle([0, 0, PAGE_W, 24], fill=MIDNAVY)
    cv.text((12, 6), 'THE WORLD ON ONE PAGE', font=typeface('sansB', 12), fill=SNOW)
    note = '47 STORIES · 26 REGIONS · 3 DECEMBER 2026'
    cv.text((PAGE_W - 12 - cv.textlength(note, font=typeface('sansB', 11)), 6), note,
            font=typeface('sansB', 11), fill=SNOW)
def paint_masthead(cv):
    cv.text((12, 28), 'THURSDAY 3 DECEMBER 2026', font=typeface('serifB', 32), fill=MIDNAVY)
    cv.text((12, 62), 'A strike hits a Kyiv mall · India redraws its parliament · the planet’s first month past 2°C',
            font=typeface('serifI', 14), fill=BRICKRED)
def paint_utc_strip(cv):
    top, bottom = 78, 114
    cv.rectangle([0, top, PAGE_W, bottom], fill=DARKNAVY)
    cell = PAGE_W / 5
    head_face, line_face, sub_face = typeface('sansB', 12), typeface('sans', 9), typeface('sans', 8)
    captions = [
        ('Kyiv mall hit', '(08:50 Kyiv)'),
        ('Rajya Sabha passes bills', '(New Delhi)'),
        ('Syrian soldiers killed in Saudi', '(naval base)'),
        ('Huang testifies to Senate', '(10:00 ET)'),
        ('Jeffers: 500 troops to Gaza', '(60 days)')]
    for k, ((when, _), (line1, line2)) in enumerate(zip(UTC_ROWS, captions)):
        cell_x = 12 + k * cell
        cv.text((cell_x, top + 3), when, font=head_face, fill=HONEY)
        cv.text((cell_x, top + 17), line1, font=line_face, fill=SNOW)
        cv.text((cell_x, top + 26), line2, font=sub_face, fill=(200, 205, 220))
        if k:
            cv.line([(cell_x - 6, top + 4), (cell_x - 6, bottom - 4)], fill=(60, 75, 110), width=1)
def paint_number_strip(cv):
    top, bottom = 116, 158
    cell = (PAGE_W - 24) / 6
    for k, (num, cap, src) in enumerate(NUMBER_CELLS):
        cell_x = 12 + k * cell
        cv.text((cell_x + 4, top + 1), num, font=typeface('sansB', 20), fill=MIDNAVY)
        rows = wrap_text(cv, cap, typeface('sans', 8), cell - 10)
        next_y = draw_para(cv, cell_x + 4, top + 23, rows[:2], typeface('sans', 8), SOOT, 9)
        cv.text((cell_x + 4, bottom - 9), src, font=typeface('sansB', 7), fill=ASHGREY)
        if k:
            cv.line([(cell_x - 2, top + 3), (cell_x - 2, bottom - 3)], fill=HAIRLINE, width=1)
    cv.line([(0, bottom + 2), (PAGE_W, bottom + 2)], fill=HAIRLINE, width=1)
def paint_hero_block(cv):
    top, bottom = 162, 370
    # --- the scene (left, darkest block on the page)
    ARTWORK['hero_mall'](cv, 12, top, 300, bottom - top)
    num_disc(cv, 12 + 16, top + 16, 11, 1, typeface('sansB', 12))
    # --- the middle text
    text_x, text_w = 322, 352
    cv.text((text_x, top + 2), 'KYIV · UKRAINE', font=typeface('sansB', 10), fill=MIDNAVY)
    grade_pill(cv, text_x + 104, top + 2, 'CONFIRMED')
    cv.text((text_x, top + 18), 'STRIKE HITS KYIV MALL', font=typeface('serifB', 24), fill=MIDNAVY)
    body = wrap_text(cv, 'A Russian strike hit the roof of the Oasis shopping centre in Obolon, Kyiv, at about 08:50 local time.',
                     typeface('sans', 10), text_w)
    next_y = draw_para(cv, text_x, top + 48, body, typeface('sans', 10), SOOT, 11)
    # Data bars: killed 4 and injured 26 share one scale of 26, so
    # the short bar reads as 4 against the full bar of 26 — never
    # as a share of some made-up total.
    bar_x = text_x + 88
    bar_w = text_x + text_w - bar_x
    bars = [('KILLED 4', 4, (176, 42, 32)), ('INJURED 26', 26, (201, 138, 27))]
    row_y = next_y + 3
    for label, val, tone in bars:
        cv.text((text_x, row_y), label, font=typeface('sansB', 10), fill=MIDNAVY)
        cv.rectangle([bar_x, row_y + 1, bar_x + int(bar_w * val / 26), row_y + 8], fill=tone)
        row_y += 11
    cv.text((text_x, row_y + 1), '06:50 UTC — 08:50 KYIV TIME · HEROIV DNIPRA METRO SHUT',
            font=typeface('sansB', 9), fill=MIDNAVY)
    next_y = row_y + 14
    cv.text((text_x, next_y), '3RD STRAIGHT DAY OF DAYTIME STRIKES ON THE CAPITAL',
            font=typeface('sansB', 10), fill=BRICKRED)
    next_y += 13
    cv.text((text_x, next_y), 'WHY IT MATTERS:', font=typeface('sansB', 9), fill=MIDNAVY)
    next_y += 12
    why = wrap_text(cv, "Daytime strikes reach a shopping centre above a metro station — the war hits Kyiv's daily life.",
                    typeface('sansI', 10), text_w)
    next_y = draw_para(cv, text_x, next_y, why, typeface('sansI', 10), SOOT, 12)
    next_y += 3
    cv.text((text_x, next_y), 'ALSO: UN COUNTS 33 KILLED IN 3 DAYS OF STRIKES (STORY 14)',
            font=typeface('sansB', 9), fill=MIDNAVY)
    cv.text((text_x, bottom - 10), 'SOURCES: KYIV INDEPENDENT · BBC · AP · REUTERS',
            font=typeface('sans', 8), fill=ASHGREY)
    # --- the map (right, a quarter of the page or more)
    map_x, map_w = 686, 326
    cv.text((map_x, top + 2), 'WHERE IT HAPPENED', font=typeface('sansB', 10), fill=MIDNAVY)
    paint_world_map(cv, map_x, top + 16, map_w, 112)
    map_face = typeface('sans', 8)
    for col_i in range(2):
        list_x = map_x + col_i * 166
        entries = MAP_INDEX[0:6] if col_i == 0 else MAP_INDEX[6:]
        line_y = top + 134
        for num, name in entries:
            cv.text((list_x, line_y), num, font=typeface('sansB', 8), fill=MIDNAVY)
            cv.text((list_x + 14, line_y), name, font=map_face, fill=SOOT)
            line_y += 12
def paint_panel(cv, px, py, pw, ph, panel):
    # The scene itself.
    scene_h = 54
    ARTWORK[panel['scene']](cv, px, py, pw, scene_h)
    cv.rectangle([px, py, px + pw, py + scene_h], outline=(0, 0, 0, 0))
    num_disc(cv, px + 13, py + 12, 10, panel['num'], typeface('sansB', 11))
    grade_pill(cv, px + 27, py + 4, panel['grade'])
    fact_badge(cv, px + pw - 4, py + 4, panel['badge'], 120)
    # The kicker line.
    cv.text((px, py + scene_h + 3), panel['kicker'], font=typeface('sansB', 8), fill=MIDNAVY)
    # The headline (two lines at most).
    head_lines = wrap_text(cv, panel['head'], typeface('sansB', 11), pw)
    next_y = draw_para(cv, px, py + scene_h + 14, head_lines[:2], typeface('sansB', 11), SOOT, 12)
    # The red fact line (two lines at most).
    fact_lines = wrap_text(cv, panel['fact'], typeface('sans', 9), pw)
    draw_para(cv, px, py + scene_h + 14 + 25, fact_lines[:2], typeface('sans', 9), BRICKRED, 11)
def paint_panel_grid(cv):
    top, ph, gap = 374, 121, 4
    cell_w = (PAGE_W - 24 - 3 * gap) // 4
    for k, panel in enumerate(PANEL_DATA):
        row, col = divmod(k, 4)
        px = 12 + col * (cell_w + gap)
        py = top + row * (ph + gap)
        paint_panel(cv, px, py, cell_w, ph, panel)
def paint_also_list(cv):
    top = 747
    cv.text((12, top), 'ALSO TODAY — STORIES 14–47',
            font=typeface('sansB', 11), fill=MIDNAVY)
    cv.line([(12, top + 14), (PAGE_W - 12, top + 14)], fill=MIDNAVY, width=1)
    # Standing rule, tightened 3 Dec 23:29: the colour lives inside the
    # item text itself — number and headline BOLD in the grade's dark
    # print colour, the grade word closing the line in that same colour;
    # the old end-of-line mini chip was too small to see and is gone.
    # The outlet stays grey. Bold runs wider: at sansB 9 eight items
    # overflowed the column, so the list runs at size 8, where measuring
    # all 34 items in code fits one line each (widest 483.8 of 494 px).
    grade_ink = {'OFFICIAL': (18, 70, 135), 'CONFIRMED': (27, 94, 32),
                 'REPORTED': (198, 110, 0), 'CLAIM': (166, 22, 16)}
    bold_face = typeface('sansB', 8)
    plain_face = typeface('sans', 8)
    row_step = 10
    for k, (num, text, tag, claim) in enumerate(ALSO_DATA):
        col, row = divmod(k, 17)
        item_x = 12 + col * 506
        item_y = top + 17 + row * row_step
        parts = tag.rsplit(' · ', 1)
        outlet, grade = (parts[0], parts[1]) if len(parts) == 2 else (None, tag)
        tone = grade_ink[grade]
        prefix = '%d. ' % num
        cv.text((item_x, item_y), prefix, font=bold_face, fill=tone)
        text_x = item_x + cv.textlength(prefix, font=bold_face)
        cv.text((text_x, item_y), text, font=bold_face, fill=tone)
        end_x = text_x + cv.textlength(text, font=bold_face)
        open_paren = ' (%s · ' % outlet if outlet else ' ('
        cv.text((end_x, item_y), open_paren, font=plain_face, fill=ASHGREY)
        grade_x = end_x + cv.textlength(open_paren, font=plain_face)
        cv.text((grade_x, item_y), grade, font=bold_face, fill=tone)
        cv.text((grade_x + cv.textlength(grade, font=bold_face), item_y), ')', font=plain_face, fill=ASHGREY)
def paint_date_check(cv):
    top, bottom = 936, 1003
    cv.rectangle([12, top, PAGE_W - 12, bottom], outline=BRICKRED, width=2)
    cv.text((20, top + 3), 'DATE CHECK — NOT 3 DECEMBER NEWS',
            font=typeface('sansB', 10), fill=BRICKRED)
    face = typeface('sans', 8)
    rows = [
        "PREVIOUS DAYS: Buffett dies, 96 (1 Dec) · Caine dies, 93 (1 Dec) · Kim Jong Un in Beijing (1 Dec) · Mauritania boat, 224 dead (1 Dec; toll 2 Dec)",
        "Schumer re-elected (1 Dec) · Lok Sabha vote 363–166 (1 Dec) · Ohio's 2,567-ballot flip found (2 Dec) · Alaska M7.5 (29 Nov) · Mexico M6.8 (30 Nov) · LA M5.0 (28 Nov)",
        "Trump $1.5T ask (2 Dec) · UN Lebanon report (1 Dec) · Slopaganda (1 Dec) · BBC review announced (2 Dec) · Wildlife bridge opened (2 Dec) · California sues Kalshi (2 Dec)",
        "Nobel chair ousted (2 Dec) · Epstein Act II passes Senate (2 Dec) · India GDP 7.9% (30 Nov) · Sensex −852 (2 Dec) · India–NZ Test drawn (1 Dec) · MSF clinic killings (27 Nov)",
        "Bad Bunny tops Wrapped (2 Dec) · UN famine warning (2 Dec) · DR Congo cobalt halt (30 Nov) · Eisenkot deal (1 Dec)",
        "NOT YET: Ohio result · ISF deployment · Epstein signature · Eisenkot govt · Hasina return (31 Dec) · Abiy president (Apr) · Spain coalition govt · RBI decision (4 Dec) · Hasan execution (4 Dec)"]
    line_y = top + 14
    for row in rows:
        cv.text((20, line_y), row, font=face, fill=SOOT)
        line_y += 9
def paint_legend(cv):
    cursor = 1007
    cursor_x = 12
    entries = [('OFFICIAL', 'authority’s own word', (31, 95, 168), SNOW),
               ('CONFIRMED', '2+ outlets', (46, 125, 50), SNOW),
               ('REPORTED', '1 outlet / monitor', (198, 110, 0), SNOW),
               ('CLAIM', 'one side’s word, unverified', (166, 22, 16), SNOW)]
    for name, desc, tone, fg in entries:
        wide = pill_tag(cv, cursor_x, cursor, name, tone, fg, typeface('sansB', 8), pad=4, tall=13)
        cv.text((cursor_x + wide + 3, cursor + 1), desc, font=typeface('sans', 9), fill=SOOT)
        cursor_x += wide + 3 + int(cv.textlength(desc, font=typeface('sans', 9))) + 12
    note = 'All times UTC, 3 December 2026.'
    cv.text((PAGE_W - 12 - cv.textlength(note, font=typeface('sans', 8)), cursor + 2), note,
            font=typeface('sans', 8), fill=ASHGREY)
def compose_page():
    page = Img.new('RGB', (PAGE_W, PAGE_H), PAPER)
    cv = Draw.Draw(page)
    paint_top_bar(cv)
    paint_masthead(cv)
    paint_utc_strip(cv)
    paint_number_strip(cv)
    paint_hero_block(cv)
    paint_panel_grid(cv)
    paint_also_list(cv)
    paint_date_check(cv)
    paint_legend(cv)
    return page
if __name__ == '__main__':
    page = compose_page()
    page.save('entry.png', optimize=True)
    print('saved entry.png', page.size, os.path.getsize('entry.png'), 'bytes')
