#!/usr/bin/env python3
"""Render the 5 December 2026 world-news sheet (1024x1024) with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import math, os, textwrap

W = H = 1024
BG = (13, 21, 38); INK = (24, 28, 38); CREAM = (247, 240, 222)
PAPER = (252, 248, 236); RED = (196, 30, 42); BURG = (94, 18, 32)
TEAL = (13, 116, 120); GOLD = (232, 178, 58); MUT = (96, 104, 118)
GREEN = (28, 128, 74); AMBER = (196, 116, 18); PURPLE = (104, 62, 150)
FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, size)
def serif(size, bold=True):
    return font("DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf", size)
def sans(size, bold=False):
    return font("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf", size)
def cond(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSans-CondensedBold.ttf", size)
    except Exception:
        return sans(size, True)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img, "RGBA")

def rr(box, rad, fill, outline=None, width=1):
    d.rounded_rectangle(box, rad, fill=fill, outline=outline, width=width)
def tw(text, f):
    return d.textbbox((0, 0), text, font=f)[2]
def fit(text, maker, start, maxw, floor=9):
    s = start
    while s > floor and tw(text, maker(s)) > maxw:
        s -= 1
    return maker(s)
def wrap(text, f, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if tw(trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines
def para(x, y, text, f, maxw, fill, leading=None, max_lines=4):
    leading = leading or int(f.size * 1.18)
    for line in wrap(text, f, maxw)[:max_lines]:
        d.text((x, y), line, font=f, fill=fill); y += leading
    return y
def pill(x, y, status):
    col = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": PURPLE}[status]
    f = sans(9, True); w = tw(status, f) + 14
    rr([x, y, x + w, y + 16], 8, col)
    d.text((x + 7, y + 2), status, font=f, fill=(255, 255, 255))
    return x + w
def badge(x, y, num, col=RED, r=13):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=col, outline=(255, 255, 255), width=2)
    f = sans(13 if num < 10 else 11, True); t = str(num)
    d.text((x + r - tw(t, f) / 2, y + r - f.size / 2 - 1), t, font=f, fill=(255, 255, 255))

KPI = [("123", "drones over Kyiv"), ("1.15M", "Gambia voters"),
       ("1961", "last US military\nexecution"), ("26", "dead in Fujian\ntunnel fire"),
       ("3rd", "night over Riyadh"), ("4", "killed Kyiv/Kaniv"),
       ("5 + ~30", "Reko Diq killed /\nhostages")]
HEROES = [
 dict(n=1, kicker="EUROPE · WAR", kind="kyiv", status="CONFIRMED",
      head="Kyiv barrage: 123 drones, 25 cruise missiles",
      deck="Overnight strikes hit Kyiv and Kaniv; 4 killed. Kaniv dam damage is a separate CLAIM.",
      why="WHY: air defence + grid face a winter test.",
      src="Wire reports"),
 dict(n=2, kicker="AFRICA · ELECTION", kind="gambia", status="CONFIRMED",
      head="Gambia votes as Barrow seeks a third term",
      deck="1.15M voters, 7 candidates, and marbles dropped into drums decide the presidency.",
      why="WHY: marble ballot tests a young democracy.",
      src="Election officials"),
 dict(n=3, kicker="AMERICAS · JUSTICE", kind="hood", status="CONFIRMED",
      head="Fort Hood: firing squad set for 1pm CST",
      deck="Scheduled, not yet carried out; first since 1961. Hasan killed 13 in 2009.",
      why="WHY: a 17-year case reaches a historic end.",
      src="US Army statements"),
]

CARDS = [
 dict(n=4, kicker="ASIA · DISASTER", kind="fujian", status="CONFIRMED",
      head="Fujian tunnel truck fire kills 26",
      deck="A truck blaze inside a tunnel left 26 dead.", src="Regional media"),
 dict(n=5, kicker="M.EAST · AIR DEFENCE", kind="riyadh", status="REPORTED",
      head="Houthi missile downed over Riyadh",
      deck="Third straight night; Farasan pier hit, limited damage.", src="Wire reports"),
 dict(n=6, kicker="ASIA · CYBER", kind="artex", status="CLAIM",
      head="Artex hackers claim; China denies",
      deck="China-linked hackers are claimed, Beijing rejects it.", src="Security reports"),
 dict(n=7, kicker="M.EAST · DIPLOMACY", kind="doha", status="REPORTED",
      head="Doha Forum opens amid stalemate",
      deck="Iran/US deadlock; Araghchi attends the forum.", src="Forum coverage"),
 dict(n=8, kicker="EUROPE · INCIDENT", kind="sarov", status="REPORTED",
      head="Sarov explosion: 5 dead",
      deck="Radiation readings reported normal after the blast.", src="Regional media"),
 dict(n=9, kicker="M.EAST · MILITARY", kind="f16", status="CLAIM",
      head="US F-16 down near Hormuz",
      deck="Pilot ejected off Oman, rescued by drone boat; cause disputed.", src="Official statements"),
 dict(n=10, kicker="M.EAST · POLITICS", kind="flags", status="REPORTED",
      head="Hezbollah protest campaign",
      deck="Qassem fronts a new protest push by the movement.", src="Regional media"),
 dict(n=11, kicker="ASIA · SECURITY", kind="reko", status="REPORTED",
      head="Reko Diq mine attack: 5 killed",
      deck="~24-30 hostages incl. foreigners; 950+ secured.", src="Wire reports"),
 dict(n=12, kicker="M.EAST · SHIPPING", kind="tanker", status="REPORTED",
      head="Tankers hit off Fujairah",
      deck="Ships struck and burning near the Strait of Hormuz.", src="Shipping reports"),
 dict(n=13, kicker="EUROPE · ENERGY", kind="power", status="CONFIRMED",
      head="Ukraine: all-day power cuts",
      deck="Grid strikes force nationwide all-day outages.", src="Energy officials"),
]
ALSO = [
 (14, "Waltz named White House press secretary", "REPORTED", "US media"),
 (15, "Bitcoin below $50k, ~$41-45k intraday range", "REPORTED", "Market reports"),
 (16, "Farasan pier hit, damage reported limited", "REPORTED", "Wire reports"),
 (17, "Kaniv dam hit, traffic closed", "CLAIM", "Local reports"),
 (18, "Gambia: marbles, not paper, cast the vote", "CONFIRMED", "Election officials"),
 (19, "Gambia field: 7 candidates for president", "CONFIRMED", "Election officials"),
 (20, "Fort Hood: first such execution since 1961", "CONFIRMED", "US Army"),
 (21, "F-16 pilot rescued by uncrewed drone boat", "CLAIM", "Official statements"),
 (22, "Hormuz cause: friendly-fire claim vs SAM belief", "CLAIM", "Both sides"),
 (23, "Reko Diq: 950+ people reported secured", "REPORTED", "Wire reports"),
 (24, "Ukraine grid strikes precede the outages", "CONFIRMED", "Energy officials"),
 (25, "Doha: Araghchi faces Iran/US stalemate", "REPORTED", "Forum coverage"),
 (26, "Fujairah fires threaten Hormuz shipping lane", "REPORTED", "Shipping reports"),
 (27, "Sarov radiation reported at normal levels", "REPORTED", "Regional media"),
 (28, "Qassem leads Hezbollah protest messaging", "REPORTED", "Regional media"),
 (29, "Beijing denies Artex hacker link", "CLAIM", "Official statements"),
 (30, "Quantum/AI encryption fears hit Bitcoin", "REPORTED", "Market reports"),
]
PINS = {1: (30.5, 50.4), 2: (-15.5, 13.4), 3: (-97.8, 31.1), 4: (118, 26),
        5: (46.7, 24.6), 6: (116, 40), 7: (51.5, 25.3), 8: (43.3, 54.9),
        9: (56.5, 26.5), 10: (35.8, 33.9), 11: (62, 29.5), 12: (56.3, 25.1),
        13: (32, 49)}

SKY = {"kyiv": (28, 38, 74), "gambia": (250, 205, 120), "hood": (196, 214, 232),
       "fujian": (52, 44, 48), "riyadh": (36, 44, 86), "artex": (18, 30, 34),
       "doha": (250, 222, 170), "sarov": (210, 220, 228), "f16": (150, 196, 230),
       "flags": (238, 226, 196), "reko": (226, 196, 150), "tanker": (120, 178, 214),
       "power": (70, 84, 110)}
def scene(kind, box):
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=SKY.get(kind, (200, 210, 220)))
    gy = y1 - max(8, h // 6)
    if kind == "kyiv":
        d.ellipse([x1 - 42, y0 + 8, x1 - 18, y0 + 32], fill=(244, 238, 200))
        for i, bh in enumerate([.45, .68, .52, .8, .58, .72, .48]):
            bx = x0 + 8 + i * (w - 16) / 7
            d.rectangle([bx, gy - bh * h * .72, bx + (w - 16) / 7 - 5, gy], fill=(16, 22, 40))
            for r in range(3):
                d.rectangle([bx + 5, gy - bh * h * .72 + 8 + r * 14, bx + 11, gy - bh * h * .72 + 14 + r * 14], fill=GOLD)
        for i in range(9):
            px, py = x0 + 18 + i * (w - 50) / 8, y0 + 14 + (i % 3) * 13
            d.line([px - 7, py, px + 7, py], fill=(255, 120, 90), width=2)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(255, 255, 255))
        d.line([x0 + 12, y0 + h * .42, x0 + w * .55, y0 + 12], fill=(255, 170, 80), width=3)
    elif kind == "gambia":
        d.ellipse([x0 + w * .68, y0 + 8, x0 + w * .68 + 34, y0 + 42], fill=(246, 166, 40))
        for i, c in enumerate([(28, 128, 74), (196, 30, 42), (30, 90, 180)]):
            bx = x0 + w * (.14 + .24 * i)
            d.rounded_rectangle([bx, gy - h * .52, bx + w * .17, gy], 7, fill=c, outline=(255, 255, 255), width=2)
            d.ellipse([bx + w * .045, gy - h * .52 - 13, bx + w * .045 + 15, gy - h * .52 + 2], fill=(255, 255, 255), outline=INK)
            for k in range(3):
                mx = bx + 10 + k * (w * .17 - 24) / 2
                d.ellipse([mx, gy - 16, mx + 9, gy - 7], fill=(255, 255, 255))
        d.rectangle([x0, gy, x1, y1], fill=(178, 128, 66))
    elif kind == "hood":
        d.polygon([(x0 + w * .12, y0 + h * .3), (x0 + w * .88, y0 + h * .3), (x0 + w * .5, y0 + h * .08)], fill=(120, 44, 44))
        for i in range(6):
            bx = x0 + w * (.17 + .115 * i)
            d.rectangle([bx, y0 + h * .32, bx + w * .055, gy], fill=(248, 248, 244), outline=(150, 158, 168))
        d.rectangle([x0 + w * .1, gy, x0 + w * .9, gy + 7], fill=(140, 148, 158))
        cx, cy, r = x0 + w * .82, y0 + h * .62, min(24, h * .3)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=INK, width=3)
        d.line([cx, cy, cx, cy - r * .72], fill=RED, width=3)
        d.line([cx, cy, cx + r * .55, cy], fill=INK, width=3)
    elif kind == "fujian":
        d.rectangle([x0, y0, x1, y1], fill=(44, 40, 44))
        d.pieslice([x0 + w * .16, y0 + h * .05, x0 + w * .84, y1 + h * .55], 180, 360, fill=(96, 88, 84))
        d.rectangle([x0 + w * .3, gy - h * .34, x0 + w * .58, gy], fill=(230, 120, 30))
        d.rectangle([x0 + w * .58, gy - h * .24, x0 + w * .72, gy], fill=(60, 90, 140))
        for i in range(5):
            fx = x0 + w * (.34 + .07 * i)
            d.polygon([(fx, gy - h * .34), (fx + 9, gy - h * (.62 + .06 * (i % 2))), (fx + 18, gy - h * .34)], fill=(246, 140, 30) if i % 2 else RED)
    elif kind == "riyadh":
        d.ellipse([x0 + 14, y0 + 8, x0 + 36, y0 + 30], fill=(244, 238, 200))
        for i, bh in enumerate([.5, .78, .62, .88, .55]):
            bx = x0 + 10 + i * (w - 20) / 5
            d.rectangle([bx, gy - bh * h * .7, bx + (w - 20) / 5 - 6, gy], fill=(22, 30, 58))
        d.arc([x0 + w * .1, y0 - h * .25, x0 + w * .95, y0 + h * .75], 300, 55, fill=(255, 170, 80), width=3)
        d.ellipse([x0 + w * .72, y0 + h * .2, x0 + w * .72 + 22, y0 + h * .2 + 22], fill=(255, 190, 70))
    elif kind == "artex":
        d.rounded_rectangle([x0 + w * .2, y0 + 3, x0 + w * .6, y1 - 3], 8, fill=(10, 18, 20), outline=TEAL, width=3)
        d.text((x0 + w * .25, y0 + h * .18), ">_ ARTEX", font=cond(13), fill=(90, 230, 170))
        d.text((x0 + w * .25, y0 + h * .58), "claim/denied", font=sans(8), fill=(220, 240, 235))
    elif kind == "doha":
        d.pieslice([x0 + w * .3, y0 + h * .08, x0 + w * .7, gy + h * .3], 180, 360, fill=TEAL)
        d.rectangle([x0 + w * .22, gy - h * .3, x0 + w * .78, gy], fill=(248, 244, 230), outline=(170, 150, 110))
        for i, c in enumerate([RED, GOLD, TEAL]):
            fx = x0 + w * (.16 + .3 * i)
            d.line([fx, gy, fx, y0 + h * .22], fill=INK, width=3)
            d.polygon([(fx, y0 + h * .22), (fx + 26, y0 + h * .3), (fx, y0 + h * .38)], fill=c)
    elif kind == "sarov":
        for i in range(3):
            bx = x0 + w * (.16 + .24 * i)
            d.rectangle([bx, gy - h * .55, bx + w * .15, gy], fill=(150, 162, 172))
            d.ellipse([bx + 4, gy - h * .72, bx + w * .15 - 4, gy - h * .48], fill=(235, 240, 242))
        d.ellipse([x0 + w * .42, y0 + 4, x0 + w * .62, y0 + h * .42], fill=(246, 150, 50))
        d.rectangle([x0, gy, x1, y1], fill=(120, 150, 110))
    elif kind == "f16":
        d.rectangle([x0, gy, x1, y1], fill=(34, 104, 160))
        cx, cy = x0 + w * .5, y0 + h * .42
        d.polygon([(cx - w * .34, cy + 8), (cx + w * .3, cy - 12), (cx + w * .38, cy), (cx - w * .2, cy + 16)], fill=(70, 84, 104))
        d.polygon([(cx - 6, cy + 6), (cx - w * .16, cy + h * .3), (cx + w * .08, cy + 8)], fill=(52, 66, 88))
        d.ellipse([cx + w * .12, cy - 13, cx + w * .28, cy - 2], fill=(170, 220, 245))
        d.line([cx - w * .34, cy + 8, x0 + 8, cy + 20], fill=(255, 255, 255), width=3)
    elif kind == "flags":
        for i in range(6):
            fx = x0 + 14 + i * (w - 28) / 5
            d.line([fx, gy, fx, y0 + h * .18], fill=INK, width=3)
            d.polygon([(fx, y0 + h * .18), (fx + 30, y0 + h * .3), (fx, y0 + h * .42)], fill=(246, 196, 40) if i % 2 else (28, 128, 74))
        for i in range(9):
            px = x0 + 16 + i * (w - 32) / 8
            d.ellipse([px - 6, gy - 16, px + 6, gy - 4], fill=(90, 70, 56))
            d.rectangle([px - 7, gy - 4, px + 7, y1], fill=(70, 80, 110))
    elif kind == "reko":
        d.polygon([(x0, gy), (x0 + w * .34, y0 + h * .14), (x0 + w * .62, gy)], fill=(164, 116, 72))
        d.polygon([(x0 + w * .42, gy), (x0 + w * .74, y0 + h * .24), (x1, gy)], fill=(196, 148, 92))
        d.rectangle([x0 + w * .4, gy - h * .26, x0 + w * .62, gy], fill=(90, 84, 78))
        d.polygon([(x0 + w * .38, gy - h * .26), (x0 + w * .51, gy - h * .44), (x0 + w * .64, gy - h * .26)], fill=(60, 56, 52))
        d.rectangle([x0, gy, x1, y1], fill=(214, 176, 118))
    elif kind == "tanker":
        d.rectangle([x0, gy - h * .18, x1, y1], fill=(30, 110, 168))
        d.polygon([(x0 + w * .12, gy - h * .2), (x0 + w * .88, gy - h * .2), (x0 + w * .78, gy + 4), (x0 + w * .22, gy + 4)], fill=(44, 52, 66))
        for i in range(4):
            d.rectangle([x0 + w * (.24 + .13 * i), gy - h * .38, x0 + w * (.34 + .13 * i), gy - h * .2], fill=(220, 120, 44))
        d.polygon([(x0 + w * .58, gy - h * .38), (x0 + w * .66, gy - h * .72), (x0 + w * .74, gy - h * .38)], fill=RED)
    elif kind == "power":
        for px in (x0 + w * .3, x0 + w * .72):
            d.line([px, gy, px, y0 + h * .16], fill=(30, 36, 48), width=5)
            d.line([px - 26, y0 + h * .26, px + 26, y0 + h * .26], fill=(30, 36, 48), width=4)
            d.line([px - 18, y0 + h * .42, px + 18, y0 + h * .42], fill=(30, 36, 48), width=4)
        d.line([x0 + w * .3 - 26, y0 + h * .26, x0 + w * .72 - 26, y0 + h * .34], fill=(240, 220, 120), width=2)
        d.line([x0 + w * .3 + 26, y0 + h * .26, x0 + w * .72 + 26, y0 + h * .34], fill=(240, 220, 120), width=2)
        d.rectangle([x0, gy, x1, y1], fill=(36, 44, 58))

LAND = [
 [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 62), (-78, 58), (-65, 50), (-55, 47), (-65, 44), (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16), (-83, 9), (-79, 9), (-83, 15), (-92, 15), (-97, 16), (-102, 18), (-105, 20), (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 55), (-150, 60), (-162, 58)],
 [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-65, -41), (-65, -47), (-69, -52), (-71, -54), (-74, -50), (-73, -44), (-72, -37), (-70, -30), (-70, -20), (-75, -15), (-79, -8), (-81, -4), (-80, 1)],
 [(-17, 15), (-16, 21), (-10, 31), (-6, 35), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (36, -20), (33, -26), (28, -33), (20, -35), (17, -32), (14, -22), (12, -15), (9, -1), (9, 4), (-8, 5), (-13, 8)],
 [(-9, 43), (-2, 44), (0, 46), (-5, 48), (-1, 50), (5, 53), (8, 55), (8, 57), (18, 56), (21, 60), (25, 60), (30, 62), (28, 66), (32, 70), (45, 68), (60, 69), (75, 72), (95, 76), (115, 73), (135, 72), (155, 70), (170, 66), (178, 65), (170, 60), (158, 52), (142, 50), (140, 40), (129, 33), (122, 31), (120, 25), (110, 20), (108, 12), (104, 8), (100, 6), (98, 10), (94, 17), (91, 22), (88, 22), (80, 13), (77, 8), (72, 20), (66, 25), (61, 25), (57, 27), (52, 26), (50, 29), (48, 30), (43, 12), (39, 21), (35, 29), (36, 36), (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44), (7, 44), (3, 43), (-2, 37), (-9, 37), (-9, 43)],
 [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32), (136, -35), (140, -38), (145, -38), (150, -37), (153, -30), (153, -25), (151, -20), (146, -19), (143, -15), (142, -11), (141, -13), (136, -15), (135, -12), (132, -11), (126, -14), (122, -17), (118, -20)],
 [(-45, 60), (-40, 63), (-32, 68), (-22, 70), (-20, 76), (-30, 82), (-45, 80), (-55, 76), (-58, 68), (-52, 61)],
 [(129, 32), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42), (139, 38), (135, 34), (130, 31)],
 [(95, 5), (100, 0), (105, -6), (110, -7), (115, -8), (120, -9), (125, -9), (131, -4), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9), (142, -8), (136, -7), (131, -8), (125, -10), (119, -10), (114, -9), (108, -8), (102, -4), (97, 2)],
 [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (1, 52), (1, 51)],
 [(167, -45), (172, -41), (174, -37), (176, -38), (174, -41), (169, -46)],
]
def world_map(box):
    x0, y0, x1, y1 = box
    rr(box, 10, (18, 52, 84), outline=(90, 140, 170), width=2)
    def proj(lon, lat):
        return (x0 + 10 + (lon + 180) / 360 * (x1 - x0 - 20),
                y0 + 26 + (78 - lat) / 138 * (y1 - y0 - 36))
    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(96, 158, 110), outline=(190, 220, 190))
    d.text((x0 + 12, y0 + 6), "WORLD MAP — pins match story numbers 1-13", font=sans(12, True), fill=(255, 255, 255))
    offs = {9: (6, -20), 12: (10, 8), 1: (-24, -18), 13: (10, -6), 5: (-26, 8), 7: (-8, -24), 10: (-26, -4), 8: (8, -20), 11: (8, -14)}
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat); dx, dy = offs.get(n, (-9, -9))
        badge(px + dx, py + dy, n, RED if n <= 3 else TEAL, r=9)

def masthead():
    rr([16, 14, 1008, 122], 12, BURG)
    d.rectangle([16, 14, 30, 122], fill=GOLD)
    d.text((44, 22), "THE WORLD IN ONE DAY  ·  ALL TEXT IN ENGLISH", font=sans(13, True), fill=GOLD)
    f = fit("Saturday 5 December 2026", lambda s: serif(s), 56, 700)
    d.text((42, 42), "Saturday 5 December 2026", font=f, fill=(255, 255, 255))
    rr([812, 28, 992, 108], 10, (255, 255, 255))
    d.text((826, 38), "30 STORIES", font=serif(22), fill=BURG)
    d.text((830, 68), "13 pictured · 7 KPI", font=sans(14, True), fill=INK)
    d.text((830, 88), "status on every item", font=sans(11), fill=MUT)
    rr([16, 128, 1008, 152], 6, RED)
    d.text((28, 132), "BREAKING  Kyiv barrage  ·  Gambia marble vote  ·  Fort Hood 1pm CST  ·  Hormuz claims disputed", font=fit("BREAKING  Kyiv barrage  ·  Gambia marble vote  ·  Fort Hood 1pm CST  ·  Hormuz claims disputed", lambda s: sans(s, True), 15, 960), fill=(255, 255, 255))

def kpi_row():
    x, y, gap = 16, 158, 7; w = (992 - gap * 6) / 7
    for i, (num, label) in enumerate(KPI):
        bx = x + i * (w + gap)
        rr([bx, y, bx + w, y + 56], 9, CREAM if i % 2 == 0 else (255, 226, 170))
        f = fit(num, lambda s: serif(s), 27, w - 14)
        d.text((bx + 8, y + 3), num, font=f, fill=RED if i % 2 == 0 else BURG)
        for j, line in enumerate(label.split("\n")):
            d.text((bx + 8, y + 32 + j * 11), line, font=sans(10, True), fill=INK)

def heroes():
    x, y, gap = 16, 222, 9; w = (992 - gap * 2) / 3; h = 214
    for i, s in enumerate(HEROES):
        bx = x + i * (w + gap)
        rr([bx, y, bx + w, y + h], 12, PAPER)
        scene(s["kind"], [bx + 7, y + 7, bx + w - 7, y + 84])
        badge(bx + 12, y + 12, s["n"], RED, 14)
        d.text((bx + 12, y + 90), s["kicker"], font=sans(10, True), fill=TEAL)
        yy = para(bx + 12, y + 104, s["head"], serif(20), w - 24, INK, 23, 2)
        yy = para(bx + 12, max(yy + 2, y + 150), s["deck"], sans(12), w - 24, (52, 58, 70), 15, 2)
        para(bx + 12, y + h - 34, s["why"], sans(10, True), w - 24, BURG, 12, 1)
        pill(bx + w - 108, y + 88, s["status"])
        d.text((bx + 12, y + h - 16), "Source: " + s["src"], font=sans(9), fill=MUT)

def cards():
    x, y, gap = 16, 442, 7; w = (992 - gap * 4) / 5; h = 110
    for i, s in enumerate(CARDS):
        bx = x + (i % 5) * (w + gap); by = y + (i // 5) * (h + gap)
        rr([bx, by, bx + w, by + h], 10, PAPER if i % 2 == 0 else CREAM)
        scene(s["kind"], [bx + 5, by + 5, bx + w - 5, by + 36])
        badge(bx + 8, by + 7, s["n"], TEAL, 11)
        pill(bx + w - 86, by + 8, s["status"])
        d.text((bx + 8, by + 40), s["kicker"], font=fit(s["kicker"], lambda z: sans(z, True), 8, w - 112, 7), fill=TEAL)
        yy = para(bx + 8, by + 51, s["head"], cond(15), w - 16, INK, 16, 2)
        para(bx + 8, max(yy + 1, by + 83), s["deck"], sans(9), w - 16, (58, 64, 76), 11, 2)
        src = "Src: " + s["src"]; sf = sans(8)
        d.text((bx + w - 8 - tw(src, sf), by + 40), src, font=sf, fill=MUT)

def date_check():
    rr([16, 678, 1008, 714], 9, (255, 214, 92), outline=GOLD, width=2)
    d.text((28, 683), "DATE CHECK — 4 Dec finals left out of leads: Bolton 6 months · US jobs -6,000 in Nov · Tunisia migrants 23 dead.", font=fit("DATE CHECK — 4 Dec finals left out of leads: Bolton 6 months · US jobs -6,000 in Nov · Tunisia migrants 23 dead.", lambda s: sans(s, True), 13, 960), fill=INK)
    d.text((28, 699), "Claims stay labelled: Hormuz F-16 cause and Kaniv dam hit are CLAIM, not settled fact; Fort Hood is scheduled, not yet done.", font=fit("Claims stay labelled: Hormuz F-16 cause and Kaniv dam hit are CLAIM, not settled fact; Fort Hood is scheduled, not yet done.", lambda s: sans(s), 12, 960), fill=(70, 52, 10))

def bottom():
    world_map([16, 722, 548, 976])
    rr([556, 722, 1008, 976], 10, (24, 34, 56), outline=(90, 120, 160), width=2)
    d.text((570, 729), "ALSO TODAY — 14-30, each with source + status", font=sans(13, True), fill=GOLD)
    y = 752
    for n, text, status, src in ALSO:
        badge(570, y - 1, n, RED if n % 3 == 0 else TEAL, r=8)
        line = text + "  ·  " + src
        f = fit(line, lambda s: sans(s), 11, 318, 9)
        d.text((592, y), line, font=f, fill=(244, 240, 228))
        col = {"CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": PURPLE}[status]
        d.ellipse([920, y + 2, 928, y + 10], fill=col)
        d.text((932, y), status, font=sans(8, True), fill=(255, 255, 255))
        y += 13.1
    d.text((16, 984), "Legend:  CONFIRMED = established  ·  REPORTED = reported, not settled  ·  CLAIM = one side claims it.  Numbers match map pins.", font=sans(11, True), fill=(230, 226, 210))
    d.text((16, 1001), "Sources named on every story: wires, officials, regional / market / shipping reports. Date-checked for Saturday 5 December 2026.", font=sans(10), fill=(170, 180, 198))

masthead(); kpi_row(); heroes(); cards(); date_check(); bottom()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, "PNG")
print(out, img.size, os.path.getsize(out))
