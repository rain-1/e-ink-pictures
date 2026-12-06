#!/usr/bin/env python3
"""Five pictures for 2026-12-06 (Sun).  Theme: standing up.

400x300, pure black / white / red.  Hard pixels, tone drawn as hatching,
one red idea per picture, a red seal with the picture number.

  1  47 + 1      - Trollope, d. 6 Dec 1882, and his pillar box
  2  Apex        - Washington Monument capped, 6 Dec 1884
  3  4 feet      - Vanguard TV3, 6 Dec 1957
  4  Fraises     - after Chardin, d. 6 Dec 1779
  5  One day     - rule 30 run on today's date and on yesterday's

Run from anywhere:  python3 archive/2026-12-06/generate.py
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 400, 300
WHT, BLK, RED = 0, 1, 2
PAL = [255, 255, 255, 0, 0, 0, 255, 0, 0] + [0] * (253 * 3)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
UNI = "/usr/share/fonts/opentype/unifont/unifont.otf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
U16 = ImageFont.truetype(UNI, 16)
YY, XX = np.mgrid[0:H, 0:W]


def mask(fn, s=4):
    """Draw with fn(d, s) at s-times scale, return a hard 1x boolean mask."""
    im = Image.new("L", (W * s, H * s), 0)
    fn(ImageDraw.Draw(im), s)
    return np.array(im.resize((W, H), Image.BOX)) > 127


def grow(m, k=1):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.array(im.filter(ImageFilter.MaxFilter(2 * k + 1))) > 127


def outlined(a, m, fill, k=1, line=BLK):
    a[grow(m, k)] = line
    a[m] = fill


def hatch(kind):
    x, y = XX, YY
    return {
        "sparse": (x % 6 == 0) & (y % 6 == 0) | (x % 6 == 3) & (y % 6 == 3),
        "dots": (x % 4 == 0) & (y % 4 == 0) | (x % 4 == 2) & (y % 4 == 2),
        "diag": (x + y) % 4 == 0,
        "cross": ((x + y) % 4 == 0) | ((x - y) % 4 == 0),
        "check": (x + y) % 2 == 0,
    }[kind]


def tone_ink(T):
    """Darkness field 0..1 -> boolean ink mask built from hatch steps."""
    ink = np.zeros((H, W), bool)
    for lo, hi, k in [(.14, .32, "sparse"), (.32, .5, "dots"), (.5, .66, "diag"),
                      (.66, .8, "cross"), (.8, .92, "check")]:
        ink |= (T >= lo) & (T < hi) & hatch(k)
    return ink | (T >= .92)


def finish(a, n, sx=W - 22, sy=H - 22, moat=False):
    im = Image.fromarray(a, "P")
    im.putpalette(PAL)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    if moat:
        d.rectangle([sx - 2, sy - 2, sx + 17, sy + 17], fill=WHT)
    d.rectangle([sx, sy, sx + 15, sy + 15], fill=RED)
    d.text((sx + 4, sy), str(n), font=U16, fill=WHT)
    assert np.array(im).max() <= 2
    im.save(os.path.join(OUT, f"{n}.png"))


def pen(a):
    im = Image.fromarray(a, "P")
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    return im, d


def lines(d, x, y, rows, fill, font=U16, lead=16):
    for i, r in enumerate(rows):
        d.text((x, y + i * lead), r, font=font, fill=fill)


# ------------------------------------------------------------------ 1
def pillar_box():
    a = np.zeros((H, W), np.uint8)
    cx, R = 112, 54
    top, bot = 76, 246
    body = (abs(XX - cx) <= R) & (YY >= top) & (YY <= bot)
    dome = mask(lambda d, s: d.pieslice([(cx - 60) * s, 36 * s, (cx + 60) * s, 100 * s], 180, 360, fill=255))
    dome &= YY < 68
    rim = mask(lambda d, s: d.rounded_rectangle([(cx - 64) * s, 66 * s, (cx + 64) * s, 77 * s], 4 * s, fill=255))
    base = (abs(XX - cx) <= 61) & (YY > bot) & (YY <= 268)
    red = body | dome | rim
    a[grow(red | base, 2)] = BLK
    a[red] = RED
    # roundness: rulings that bunch toward the shaded edge
    for th in range(30, 88, 5):
        x = int(round(cx + R * math.sin(math.radians(th))))
        a[top:bot + 1, x] = BLK
    a[dome & hatch("diag") & (XX > cx + 14)] = BLK
    a[rim & (XX > cx + 30) & (XX % 2 == 0)] = BLK
    a[top + 6:bot - 5, cx - 38:cx - 36] = WHT
    a[grow(rim, 1) & ~rim & (YY > 70)] = BLK
    im, d = pen(a)
    d.arc([cx - R, 82, cx + R, 94], 0, 180, fill=BLK)
    d.arc([cx - R, 232, cx + R, 244], 0, 180, fill=BLK)
    d.rounded_rectangle([cx - 32, 99, cx + 32, 109], 3, fill=BLK)        # the slot
    d.arc([cx - 38, 90, cx + 38, 112], 200, 340, fill=BLK, width=2)       # its hood
    d.rectangle([cx - 30, 120, cx + 30, 228], outline=BLK)                # door
    d.rectangle([cx - 20, 128, cx + 20, 160], fill=WHT, outline=BLK)      # times plate
    for y in (134, 139, 144, 149, 154):
        d.line([cx - 15, y, cx + (15 if y != 154 else 4), y], fill=BLK)
    f = ImageFont.truetype(INTER, 24)
    d.text((cx - d.textlength("VR", font=f) / 2, 170), "VR", font=f, fill=BLK)
    d.ellipse([cx + 21, 196, cx + 26, 201], fill=BLK)                     # keyhole
    d.line([cx - 58, 251, cx + 58, 251], fill=WHT)
    d.line([14, 269, 386, 269], fill=BLK, width=2)
    a = np.array(im)
    # December: a cap of snow, and drifts
    snow = mask(lambda d, s: [d.ellipse([(x - r) * s, (y - q) * s, (x + r) * s, (y + q) * s], fill=255)
                              for x, y, r, q in [(cx, 44, 44, 12), (cx - 30, 50, 18, 8), (cx + 26, 51, 22, 8),
                                                 (cx - 4, 38, 26, 10), (cx + 46, 56, 9, 5), (cx - 47, 55, 8, 5)]])
    outlined(a, snow, WHT, 2)
    drift = mask(lambda d, s: [d.ellipse([(x - r) * s, (268 - q) * s, (x + r) * s, (268 + q) * s], fill=255)
                               for x, r, q in [(cx - 66, 26, 9), (cx + 70, 34, 11), (cx + 40, 14, 6), (300, 60, 5)]])
    drift &= YY < 269
    a[grow(drift, 1) & (YY < 269) & ~base & ~grow(base, 2)] = BLK
    a[drift & ~grow(base, 2)] = WHT
    random.seed(6)
    for _ in range(60):                                                   # a little weather
        x, y = random.randrange(6, 394), random.randrange(6, 250)
        if a[max(0, y - 3):y + 4, max(0, x - 3):x + 4].any() or (x > 196 and 30 < y < 230):
            continue
        a[y, x] = BLK
        if random.random() < .4:
            a[y, x + 1] = a[y + 1, x] = BLK
    im, d = pen(a)
    f = ImageFont.truetype(INTER, 58)
    d.text((204, 34), "47+1", font=f, fill=BLK)
    lines(d, 206, 118, ["Anthony Trollope,", "d. 6 December 1882.", "", "Forty-seven novels",
                        "and one piece of", "street furniture."], BLK)
    finish(np.array(im), 1)


# ------------------------------------------------------------------ 2
def apex():
    a = np.full((H, W), BLK, np.uint8)
    cx, y_base, ppf = 104, 280, 260 / 555.43
    y_shaft = y_base - 500 * ppf
    y_top = y_base - 555.43 * ppf
    hw0, hw1 = 55.125 / 2 * ppf, 34.46 / 2 * ppf
    ob = mask(lambda d, s: d.polygon([((cx - hw0) * s, y_base * s), ((cx - hw1) * s, y_shaft * s), (cx * s, y_top * s),
                                      ((cx + hw1) * s, y_shaft * s), ((cx + hw0) * s, y_base * s)], fill=255), s=8)
    a[ob] = WHT
    y150 = int(round(y_base - 150 * ppf))
    a[ob & (YY > y150) & (YY % 3 == 0)] = BLK                 # the older, other marble
    a[ob & (YY == int(y_shaft))] = BLK
    a[ob & (XX > cx + 4) & (YY < y150) & (YY > y_shaft) & hatch("sparse")] = BLK
    ytip = int(np.argmax(ob[:, cx]))
    a[ytip - 1, cx] = RED                                     # 8.9 inches, to scale (rounded up)
    a[y_base:y_base + 2, :] = WHT
    a[(YY > y_base + 3) & hatch("sparse")] = WHT
    im, d = pen(a)
    d.line([cx - 40, y150, cx - 16, y150], fill=WHT)
    d.text((cx - 92, y150 - 8), "150 ft", font=U16, fill=WHT)
    # the loupe
    ox, oy, r = 292, 96, 76
    for i in range(0, 100, 2):                                # dotted leader
        t = i / 100
        px = cx + 3 + t * (ox - r * .96 - cx - 3)
        py = ytip - 1 + t * (oy - r * .28 - ytip + 1)
        d.point((px, py), fill=WHT)
    d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=BLK, outline=WHT, width=2)
    a = np.array(im)
    inside = (XX - ox) ** 2 + (YY - oy) ** 2 < (r - 4) ** 2
    ay, k, ppi = oy - 54, 5.6 / 2 / 8.9, 9.0
    tri = (abs(XX - ox) <= (YY - ay) * k) & (YY >= ay)
    yj = int(ay + 8.9 * ppi)
    a[tri & inside] = WHT
    a[tri & inside & (YY > yj + 2) & (XX > ox + 6) & hatch("dots")] = BLK
    a[tri & inside & (YY < yj)] = RED
    a[tri & inside & (YY < yj) & (XX > ox + 2) & ((XX + YY) % 3 == 0)] = BLK
    a[tri & inside & (YY >= yj) & (YY < yj + 2)] = BLK
    im, d = pen(a)
    bx = ox + 38
    d.line([bx, ay, bx, yj], fill=WHT)
    d.line([bx - 3, ay, bx + 3, ay], fill=WHT)
    d.line([bx - 3, yj, bx + 3, yj], fill=WHT)
    d.text((229, 68), "8.9 in", font=U16, fill=WHT)
    lines(d, 194, 184, ["Washington Monument,", "capped 6 Dec 1884 with", "a point of aluminium.",
                        "At left it is to scale:", "a third of a pixel."], WHT)
    finish(np.array(im), 2)


# ------------------------------------------------------------------ 3
def four_feet():
    a = np.zeros((H, W), np.uint8)
    hz = 206
    rnd = random.Random(1957)
    # the cloud where the rocket was
    puffs = []
    x, y, r = 340.0, 198.0, 16.0
    while y > -70:
        for _ in range(3):
            puffs.append((x + rnd.uniform(-r, r) * .9, y + rnd.uniform(-8, 8), r * rnd.uniform(.55, 1.0)))
        y -= r * .42
        x += rnd.uniform(-4, 8)
        r = min(r * 1.06, 70)
    sm = Image.new("P", (W, H), 0)
    ds = ImageDraw.Draw(sm)
    for px, py, pr in puffs:                                   # black billows, lit from the left
        ds.ellipse([px - pr, py - pr, px + pr, py + pr], fill=BLK)
        ds.arc([px - pr + 3, py - pr + 3, px + pr - 3, py + pr - 3], 170, 285, fill=2)
        if pr > 26:
            ds.arc([px - pr + 7, py - pr + 7, px + pr - 7, py + pr - 7], 185, 250, fill=2)
    sm = np.array(sm)
    smoke = (sm > 0) | grow(sm > 0, 1)
    smoke &= YY < hz
    im, d = pen(a)
    # gantry
    gx0, gx1, gt = 262, 278, 84
    for yy in range(gt, hz, 13):
        d.line([gx0, yy, gx1, yy + 13], fill=BLK)
        d.line([gx1, yy, gx0, yy + 13], fill=BLK)
        d.line([gx0, yy, gx1, yy], fill=BLK)
    d.line([gx0, gt, gx0, hz], fill=BLK, width=2)
    d.line([gx1, gt, gx1, hz], fill=BLK, width=2)
    d.line([gx1, gt + 6, gx1 + 22, gt + 6], fill=BLK, width=2)
    d.line([gx1, gt + 26, gx1 + 22, gt + 6], fill=BLK)
    d.line([0, hz, W, hz], fill=BLK)
    a = np.array(im)
    a[smoke] = np.where(sm == 2, WHT, BLK)[smoke]
    # scrub
    for _ in range(420):
        gx, gy = rnd.randrange(0, W), rnd.randrange(hz + 3, H)
        ln = 2 + (gy - hz) // 14
        for i in range(ln):
            xx = gx + (i // 2) * rnd.choice((-1, 1))
            if 0 <= xx < W and gy - i > hz:
                a[gy - i, xx] = BLK
    # the satellite: six rods, two of them bent, and a polished ball
    sx, sy, R = 112, 226, 44
    im, d = pen(a)
    for ang, ln, kink in [(152, 82, 0), (104, 46, 0), (62, 80, -34), (24, 84, 0), (-9, 86, 22), (196, 70, 0)]:
        t = math.radians(ang)
        p0 = (sx + R * .9 * math.cos(t), sy - R * .9 * math.sin(t))
        pts = [p0]
        if kink:
            pm = (sx + (R + ln * .55) * math.cos(t), sy - (R + ln * .55) * math.sin(t))
            t2 = math.radians(ang + kink)
            pts += [pm, (pm[0] + ln * .45 * math.cos(t2), pm[1] - ln * .45 * math.sin(t2))]
        else:
            pts.append((sx + (R + ln) * math.cos(t), sy - (R + ln) * math.sin(t)))
        d.line(pts, fill=WHT, width=4)
        d.line(pts, fill=BLK, width=2)
    a = np.array(im)
    sh = ((XX - sx - 16) / 58.0) ** 2 + ((YY - sy - R + 2) / 7.0) ** 2 < 1
    a[sh & hatch("diag")] = BLK
    dx, dy = (XX - sx) / R, (YY - sy) / R
    rr2 = dx * dx + dy * dy
    ball = rr2 < 1
    nz = np.sqrt(np.clip(1 - rr2, 0, 1))
    lam = np.clip(-.55 * dx - .6 * dy + .58 * nz, 0, 1)
    Tb = 1 - lam ** .8
    Tb = np.where((dy > .16) & (dy < .5), np.minimum(Tb + .32, 1), Tb)     # the ground, mirrored
    Tb = np.where(dy >= .5, np.maximum(Tb - .25, .3), Tb)
    a[grow(ball, 2)] = BLK
    a[ball] = WHT
    a[ball & tone_ink(Tb)] = BLK
    a[((XX - sx + 15) ** 2 + (YY - sy + 19) ** 2 < 30)] = WHT
    im, d = pen(a)
    for i, (bx, by) in enumerate([(166, 164), (204, 140), (242, 116)]):
        d.rectangle([bx - 3, by - 1, bx + 34, by + 16], fill=WHT)
        d.text((bx, by), "beep", font=U16, fill=RED)
        d.text((bx + 1, by), "beep", font=U16, fill=RED)
    f = ImageFont.truetype(INTER, 46)
    d.text((12, 6), "4 FEET", font=f, fill=BLK)
    lines(d, 14, 60, ["Vanguard TV3, 6 Dec 1957:", "up four feet, then down.", "The satellite was thrown",
                      "clear, still calling."], BLK)
    finish(np.array(im), 3, moat=True)


# ------------------------------------------------------------------ 4
def fraises():
    a = np.full((H, W), BLK, np.uint8)
    back, front = 214, 270
    a[(YY >= back) & (YY < front)] = WHT
    a[(YY >= back) & (YY < front) & hatch("sparse")] = BLK
    a[(YY >= front - 1) & (YY < front + 1)] = BLK
    rnd = random.Random(1761)

    def shadow(cx, cy, rx, ry, kind="diag"):
        m = ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 < 1
        a[m & (YY >= back) & (YY < front) & hatch(kind)] = BLK

    # glass of water, half full
    gx, gt, gb = 78, 124, 240

    def half(y):
        return 27 - 8 * (y - gt) / (gb - gt)
    glass = (abs(XX - gx) <= 27 - 8 * (YY - gt) / (gb - gt)) & (YY >= gt) & (YY <= gb)
    glass |= mask(lambda d, s: d.ellipse([(gx - 19) * s, (gb - 5) * s, (gx + 19) * s, (gb + 5) * s], fill=255))
    shadow(gx + 34, gb + 2, 42, 7)
    a[grow(glass, 1)] = WHT
    a[grow(glass, 1) & (YY >= back)] = BLK
    a[glass] = BLK
    wl = 180
    a[glass & (YY > wl) & hatch("sparse")] = WHT
    im, d = pen(a)
    d.ellipse([gx - 27, gt - 6, gx + 27, gt + 6], fill=BLK, outline=WHT)
    hwl = half(wl)
    d.ellipse([gx - hwl, wl - 5, gx + hwl, wl + 5], fill=BLK, outline=WHT)
    d.line([gx - hwl + 3, wl, gx + hwl - 3, wl], fill=WHT)
    d.ellipse([gx - 17, gb - 9, gx + 17, gb + 1], fill=WHT)
    d.ellipse([gx - 13, gb - 7, gx + 9, gb - 2], fill=BLK)
    d.line([gx - 17, gt + 14, gx - 13, gb - 14], fill=WHT, width=2)
    d.line([gx - 12, wl + 10, gx - 10, gb - 18], fill=WHT)
    d.line([gx + 15, gt + 12, gx + 12, wl - 10], fill=WHT)
    a = np.array(im)

    # basket
    bx, by0, by1 = 216, 206, 242
    hwb = 82 - 20 * (YY - by0) / (by1 - by0)
    basket = (abs(XX - bx) <= hwb) & (YY >= by0) & (YY <= by1)
    shadow(bx + 60, by1 + 1, 70, 8)
    a[grow(basket, 1)] = BLK
    a[basket] = WHT
    u = XX - bx
    weave = ((YY - by0) % 6 == 5) | (((u // 7 + (YY - by0) // 6) % 2 == 0) & (u % 7 == 0)) | \
            (((u // 7 + (YY - by0) // 6) % 2 == 1) & (u % 7 == 3) & ((YY - by0) % 6 < 3))
    a[basket & weave] = BLK
    a[basket & (u > 30) & hatch("diag")] = BLK
    a[basket & (u > 58) & hatch("check")] = BLK
    rimm = (abs(XX - bx) <= 84) & (YY >= by0 - 3) & (YY <= by0 + 3)
    a[grow(rimm, 1)] = BLK
    a[rimm] = WHT
    a[rimm & ((XX + YY) % 5 < 2)] = BLK

    # the monument of berries
    apx, apy, hb = bx - 2, 92, 76

    def cone_hw(y):
        t = (y - apy) / (by0 - apy)
        return hb * max(t, 0) ** .82 + 4

    berries = []
    y = by0 - 4.0
    row = 0
    while y > apy - 2:
        hw = cone_hw(y) - 4
        n = int(hw * 2 // 11)
        off = 5.5 if row % 2 else 0
        xs = [apx + (i - n / 2) * 11 + off for i in range(n + 1)] if n else [apx]
        for x in xs:
            if abs(x - apx) <= hw:
                berries.append((x + rnd.uniform(-1.6, 1.6), y + rnd.uniform(-1.6, 1.6)))
        y -= 8.5
        row += 1
    berries.sort(key=lambda p: p[1])
    im, d = pen(a)
    for x, y in berries:
        r = rnd.uniform(5.6, 6.6)
        d.ellipse([x - r - 1, y - r - 1, x + r + 1.6, y + r + 2.2], fill=BLK)
        d.ellipse([x - r, y - r, x + r, y + r + .8], fill=RED)
        side = (x - apx) / hb
        if side < .25:
            d.point((x - 2, y - 3), fill=WHT)
            if side < -.1:
                d.point((x - 3, y - 2), fill=WHT)
        for _ in range(3):                                      # seeds
            d.point((x + rnd.randint(-3, 4), y + rnd.randint(-1, 5)), fill=BLK)
    a = np.array(im)
    a[(a == RED) & (XX - apx > 26) & hatch("dots")] = BLK
    a[(a == RED) & (XX - apx > 50) & hatch("diag")] = BLK

    # peach and two cherries
    px, py, pr = 328, 238, 23
    shadow(px + 22, py + pr - 1, 34, 6)
    shadow(300, 264, 26, 4)
    dx, dy = (XX - px) / pr, (YY - py) / pr
    rr2 = dx * dx + dy * dy
    peach = rr2 < 1
    lam = np.clip(-.5 * dx - .55 * dy + .67 * np.sqrt(np.clip(1 - rr2, 0, 1)), 0, 1)
    a[grow(peach, 1)] = BLK
    a[peach] = WHT
    a[peach & tone_ink(1 - lam ** .7)] = BLK
    im, d = pen(a)
    d.arc([px - 30, py - pr - 2, px + 4, py + pr + 6], 285, 62, fill=BLK)
    d.line([px - 3, py - pr - 5, px - 1, py - pr + 2], fill=WHT, width=2)
    for cxx, cyy in [(284, 256), (302, 259)]:
        d.ellipse([cxx - 8, cyy - 8, cxx + 8, cyy + 8], fill=BLK)
        d.point((cxx - 3, cyy - 4), fill=WHT)
        d.point((cxx - 4, cyy - 3), fill=WHT)
        d.point((cxx - 3, cyy - 3), fill=WHT)
    d.line([284, 248, 288, 236, 296, 228], fill=BLK)
    d.line([302, 251, 300, 238, 296, 228], fill=BLK)
    d.line([294, 227, 298, 229], fill=BLK, width=2)
    # two white carnations, stems toward the basket
    d.line([116, 256, 150, 262, 196, 259], fill=BLK, width=2)
    d.line([146, 250, 176, 262, 214, 264], fill=BLK, width=2)
    d.line([160, 262, 168, 255], fill=BLK)
    d.line([188, 262, 181, 268], fill=BLK)
    a = np.array(im)
    for fx, fy, fr, ph in [(108, 254, 13, 0.3), (140, 247, 12, 1.9)]:
        th = np.arctan2(YY - fy, XX - fx)
        rad = np.hypot(XX - fx, (YY - fy) * 1.15)
        edge = fr * (1 + .16 * np.sin(9 * th + ph) + .09 * np.sin(15 * th + 2 * ph))
        m = rad < edge
        outlined(a, m, WHT, 1)
        for q in (.36, .68):
            ring = np.abs(rad - q * fr * (1 + .2 * np.sin(7 * th + ph * 3 + q * 9))) < .6
            a[ring & m & (np.sin(4 * th + q * 20) > -.2)] = BLK
    im, d = pen(a)
    d.text((10, 278), "after Chardin, d. 6 Dec 1779", font=U16, fill=WHT)
    finish(np.array(im), 4)


# ------------------------------------------------------------------ 5
def one_day():
    cell, cols, rows = 2, W // 2, H // 2
    pad = rows + 4

    def run(n):
        bits = [int(c) for c in bin(n)[2:]][::-1]               # low bit first
        row = np.zeros(cols + 2 * pad, np.uint8)
        s = (len(row) - len(bits)) // 2
        row[s:s + len(bits)] = bits
        out = []
        for _ in range(rows):
            out.append(row[pad:pad + cols].copy())
            l, r = np.roll(row, 1), np.roll(row, -1)
            row = l ^ (row | r)                                # rule 30
        return np.array(out)

    today, yday = run(20261206), run(20261205)
    g = np.where(today != yday, RED, today).astype(np.uint8)
    a = np.kron(g, np.ones((cell, cell), np.uint8))
    im, d = pen(a)
    lines(d, 8, 6, ["rule 30 on", "20261206,", "low bit first"], BLK)
    r3 = ["red: where", "yesterday", "disagrees"]
    for i, t in enumerate(r3):
        d.text((W - 8 - 8 * len(t), 6 + 16 * i), t, font=U16, fill=BLK)
    finish(np.array(im), 5, moat=True)


if __name__ == "__main__":
    pillar_box(); apex(); four_feet(); fraises(); one_day()
    print("wrote 5 pictures to", OUT)
