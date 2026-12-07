#!/usr/bin/env python3
"""Five pictures for 2026-12-07 (Mon).  Theme: becoming something else.

400x300, pure black / white / red.  Hard pixels, tone drawn as hatching,
one red idea per picture, a red seal with the picture number.

  1  Daphne      - Bernini, b. 7 Dec 1598: a hand going to laurel (silent)
  2  The plough  - Willa Cather, b. 7 Dec 1873: the plough inside the sun (silent)
  3  942,699     - Baekeland's patent, 7 Dec 1909: a plug, exploded, isometric
  4  (1)         - Chomsky, b. 7 Dec 1928: the tree of a sentence
  5  Soundings   - a chart of numbers only, seeded 20261207 (silent)

Run from anywhere:  python3 archive/2026-12-07/generate.py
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
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
U16 = ImageFont.truetype(UNI, 16)
YY, XX = np.mgrid[0:H, 0:W]
S = 4


def mask(fn, s=S):
    """Draw with fn(d, s) at s-times scale, return a hard 1x boolean mask."""
    im = Image.new("L", (W * s, H * s), 0)
    fn(ImageDraw.Draw(im), s)
    return np.array(im.resize((W, H), Image.BOX)) > 127


def grow(m, k=1):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.array(im.filter(ImageFilter.MaxFilter(2 * k + 1))) > 127


def hatch(kind):
    x, y = XX, YY
    return {
        "sparse": (x % 6 == 0) & (y % 6 == 0) | (x % 6 == 3) & (y % 6 == 3),
        "dots": (x % 4 == 0) & (y % 4 == 0) | (x % 4 == 2) & (y % 4 == 2),
        "diag": (x + y) % 4 == 0,
        "cross": ((x + y) % 4 == 0) | ((x - y) % 4 == 0),
        "check": (x + y) % 2 == 0,
    }[kind]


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


def limb(d, s, pts, ws):
    """Tapered round-ended stroke through pts with widths ws (1x units)."""
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], ws, ws[1:]):
        n = int(math.hypot(x1 - x0, y1 - y0) * 2) + 2
        for i in range(n + 1):
            t = i / n
            x, y, r = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, (w0 + (w1 - w0) * t) / 2
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)


# ------------------------------------------------------------------ 1
def daphne():
    rng = random.Random(1598)
    a = np.full((H, W), BLK, np.uint8)
    # base x, y, angle from vertical (deg), phalanges, curl per joint, widths
    fingers = [
        (166, 180, -15, [31, 23, 18], -3, 17, 13),
        (188, 172, -4, [35, 26, 20], 2, 18, 13),
        (210, 174, 7, [31, 24, 18], 5, 17, 13),
        (230, 184, 19, [24, 18, 14], 8, 14, 11),
        (243, 236, 50, [34, 24], -8, 21, 16),          # the thumb
    ]
    joints, tips = [], []

    def draw_hand(d, s):
        d.polygon([(x * s, y * s) for x, y in
                   [(157, 182), (240, 186), (250, 232), (236, 264), (174, 266), (155, 228)]], fill=255)
        limb(d, s, [(157, 182), (240, 186), (250, 232), (236, 264), (174, 266), (155, 228), (157, 182)], [16] * 7)
        limb(d, s, [(204, 262), (207, 282), (211, 306)], [60, 58, 64])
        for bx, by, ang, ph, curl, w0, w1 in fingers:
            pts, ws = [(bx, by)], [w0]
            x, y, th = bx, by, ang
            for i, l in enumerate(ph):
                x += l * math.sin(math.radians(th))
                y -= l * math.cos(math.radians(th))
                pts.append((x, y))
                last = i == len(ph) - 1
                ws.append(w0 + (w1 + 2 - w0) * (i + 1) / len(ph))
                if not last:
                    joints.append((x, y, th, ws[-1]))
                    th += curl
            limb(d, s, pts, ws)
            # the tip draws out into wood
            tx, ty = x + 13 * math.sin(math.radians(th)), y - 13 * math.cos(math.radians(th))
            limb(d, s, [(x, y), (tx, ty)], [ws[-1] * .86, 3.2])
            tips.append((tx, ty, th))

    hand = mask(draw_hand)
    tips = tips[:5]
    joints = joints[:9]
    a[hand] = WHT
    # shade: the side away from the light, hatched
    edge = hand & ~np.roll(hand, -7, axis=1)
    a[edge & hatch("diag")] = BLK
    deep = hand & ~np.roll(hand, -3, axis=1)
    a[deep & hatch("check")] = BLK

    # twigs out of the fingertips, and their leaves
    twigs, leaves = [], []
    for k, (x, y, th) in enumerate(tips):
        n = [5, 7, 6, 4, 3][k]
        pts = [(x, y)]
        for i in range(n):
            th += rng.uniform(-11, 11) + (-4 if k < 2 else 3)
            x += 9 * math.sin(math.radians(th))
            y -= 9 * math.cos(math.radians(th))
            pts.append((x, y))
            side = 1 if (i + k) % 2 else -1
            if i > 0:
                leaves.append((x, y, th + side * rng.uniform(38, 60), rng.uniform(17, 25)))
        leaves.append((x, y, th + rng.uniform(-8, 8), rng.uniform(20, 27)))
        twigs.append(pts)
        if n >= 5:                                           # one side shoot
            bx, by = pts[2]
            bt = th + (48 if k % 2 else -48)
            sp = [(bx, by)]
            for i in range(3):
                bx += 8 * math.sin(math.radians(bt))
                by -= 8 * math.cos(math.radians(bt))
                sp.append((bx, by))
                bt += rng.uniform(-10, 10)
                if i:
                    leaves.append((bx, by, bt + (50 if i % 2 else -50), rng.uniform(15, 21)))
            leaves.append((bx, by, bt, rng.uniform(18, 23)))
            twigs.append(sp)
    wood = mask(lambda d, s: [limb(d, s, p, [3.4] + [2.2] * (len(p) - 1)) for p in twigs])
    a[wood] = WHT
    ribs = []
    rng.shuffle(leaves)
    for x, y, th, L in leaves:
        t = math.radians(th)
        ux, uy = math.sin(t), -math.cos(t)
        wd = L * 0.19
        poly = []
        for sgn in (1, -1):
            for i in (range(0, 13) if sgn > 0 else range(12, -1, -1)):
                q = i / 12
                hw = wd * math.sin(math.pi * q) ** 0.75 * sgn
                poly.append((x + ux * L * q - uy * hw, y + uy * L * q + ux * hw))
        m = mask(lambda d, s: d.polygon([(px * s, py * s) for px, py in poly], fill=255))
        a[grow(m, 1)] = BLK
        a[m] = RED
        ribs.append((x + ux * 3, y + uy * 3, x + ux * (L - 4), y + uy * (L - 4)))
    im, d = pen(a)
    for r in ribs:
        d.line(r, fill=BLK)
    # creases at the knuckles, lines in the palm
    for x, y, th, w in joints:
        t = math.radians(th)
        px, py = math.cos(t), math.sin(t)
        d.line([x - px * w * .30, y - py * w * .30, x + px * w * .22, y + py * w * .22], fill=BLK)
    def bez(p0, p1, p2):
        d.line([((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1])
                for t in [i / 16 for i in range(17)]], fill=BLK)
    bez((228, 202), (196, 214), (206, 262))        # round the ball of the thumb
    bez((160, 212), (192, 214), (222, 196))
    bez((163, 228), (190, 224), (204, 236))
    bez((184, 272), (206, 278), (230, 271))        # the wrist
    a = np.array(im)
    finish(a, 1)


# ------------------------------------------------------------------ 2
def plough():
    a = np.zeros((H, W), np.uint8)
    cx, cy, R = 200, 116, 93
    a[(XX - cx) ** 2 + (YY - cy) ** 2 <= R * R] = RED
    rng = np.random.default_rng(1873)
    bump = np.cumsum(rng.normal(0, .35, W))
    bump -= np.linspace(bump[0], bump[-1], W)
    gy = 214 - 40 * np.exp(-((np.arange(W) - 206) / 100.0) ** 2) + bump * .6
    ground = YY >= gy[None, :]
    a[ground] = BLK
    # furrows running to the rise
    vx, vy = 206.0, 172.0
    dy = (YY - vy).clip(1)
    u = (XX - vx) / dy                      # slope coordinate of each ground pixel
    k = np.floor(u * 9.0 + .5)
    fur = np.abs(u * 9.0 - k) * dy / 9.0 < .55
    depth = YY - gy[None, :]
    keep = (depth > 26) | ((depth > 12) & (k % 2 == 0) & hatch("check")) | ((depth > 20) & hatch("check"))
    a[ground & fur & keep & (depth > 12)] = WHT
    stub = rng.random((H, W)) < .012
    a[ground & stub & (depth > 30) & ~fur] = WHT

    # the plough, standing on the rise
    ox, oy, sc = 204, 173, 1.28

    def P(x, y):
        return ((ox + x * sc) * S, (oy + y * sc) * S)

    def draw(d, s):
        def ln(pts, w):
            limb(d, 1, [P(*p) for p in pts], [w * sc * S] * len(pts))
        # beam (the tongue), swept up at the front
        ln([(-16, -37), (10, -39), (36, -43), (58, -50), (66, -52)], 4.2)
        ln([(66, -52), (70, -47)], 3)                              # clevis
        d.ellipse([P(67, -47)[0], P(67, -47)[1], P(74, -40)[0], P(74, -40)[1]], outline=255, width=int(1.6 * S))
        # handles
        ln([(2, -8), (-22, -34), (-48, -64), (-58, -70), (-68, -70)], 3.4)
        ln([(-6, -4), (-30, -28), (-54, -54), (-64, -60), (-74, -60)], 3.4)
        ln([(-33, -44), (-40, -37)], 2.4)
        ln([(-20, -32), (-16, -37)], 2.6)
        # standard, mouldboard and share
        ln([(2, -39), (0, -18)], 4.5)
        d.polygon([P(*p) for p in [(-24, -1), (-12, -1), (34, -1), (20, -12), (10, -24), (4, -33),
                                   (-8, -36), (-20, -30), (-27, -16)]], fill=255)
        ln([(-30, 0), (34, 0)], 2.4)                                # landside
        # coulter
        ln([(30, -42), (28, -14), (25, -3)], 2.4)
        # gauge wheel
        ln([(52, -48), (52, -10)], 2.4)
        c = P(52, -10)
        r = 9.5 * sc * S
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=255, width=int(2.2 * S))
        for q in range(4):
            t = q * math.pi / 4 + .3
            d.line([c[0] - r * math.cos(t), c[1] - r * math.sin(t), c[0] + r * math.cos(t), c[1] + r * math.sin(t)],
                   fill=255, width=int(1.2 * S))

    a[mask(draw)] = BLK
    # a few stalks of grass against the disc
    r2 = random.Random(7)
    im, d = pen(a)
    for _ in range(46):
        x = r2.uniform(100, 310)
        if 150 < x < 262 and r2.random() < .75:
            continue
        y = gy[int(x)]
        d.line([x, y + 1, x + r2.uniform(-3, 3), y - r2.uniform(3, 9)], fill=BLK)
    a = np.array(im)
    finish(a, 2)


# ------------------------------------------------------------------ 3
def bakelite():
    a = np.zeros((H, W), np.uint8)
    cx = 118
    Rr = 47
    A, B = Rr * 1.2247, Rr * 0.7071          # isometric circle

    def iso(u, v):
        return (u - v) * .866, (u + v) * .5

    def ell(cy, ax, bx, x0=cx):
        return mask(lambda d, s: d.ellipse([(x0 - ax) * s, (cy - bx) * s, (x0 + ax) * s, (cy + bx) * s], fill=255))

    def cyl(cy, ax, bx, h, x0=cx):
        top = ell(cy, ax, bx, x0)
        side = ell(cy + h, ax, bx, x0) | ((abs(XX - x0) <= ax) & (YY >= cy) & (YY <= cy + h))
        return top, side & ~top

    def put_cyl(cy, ax, bx, h, x0, top_fill, side_fill):
        top, side = cyl(cy, ax, bx, h, x0)
        a[grow(top | side, 1)] = BLK
        a[side] = side_fill
        a[top] = top_fill
        return top, side

    y_cap, h_cap = 82, 25
    y_base, h_base = 180, 10
    drop = 46
    term = {"E": (4, -19), "L": (27, 5), "N": (-23, -3)}        # screen offsets on the base
    iso_t = lambda p: p
    # centre line
    for y in range(8, 262):
        if y % 6 < 3:
            a[y, cx] = BLK
    # pins (earth first: it stands behind the base)
    for name in ("E", "L", "N"):
        dx, dy = iso_t(term[name])
        r = 8.5 if name == "E" else 6.5
        x0, y0 = int(round(cx + dx)), y_base + dy + (drop if name != "E" else 22)
        ln = 46 if name == "E" else 32
        top, side = put_cyl(y0, r * 1.2247, r * .7071, ln, x0, WHT, WHT)
        a[side & (XX > x0 + 1) & (XX % 2 == 0)] = BLK            # brass: rulings on the shaded side
        a[side & (XX == x0 - 4)] = BLK
        for y in range(int(y_base + dy), int(y0)):
            if y % 4 < 2:
                a[y, x0] = BLK
    # the cord, leaving down and to the left along an isometric axis
    def cord(d, s):
        p0 = (cx + iso(0, Rr - 4)[0], y_base + iso(0, Rr - 4)[1])
        p1 = (cx + iso(0, 190)[0], y_base + iso(0, 190)[1])
        d.line([p0[0] * s, p0[1] * s, p1[0] * s, p1[1] * s], fill=255, width=13 * s)
    cm = mask(cord)
    # base
    a[grow(cm, 1)] = BLK
    a[cm] = WHT
    a[cm & hatch("cross")] = BLK                                 # braid
    top, side = put_cyl(y_base, A, B, h_base, cx, WHT, BLK)
    a[top & hatch("dots")] = BLK
    rim = top & ~ell(y_base, A - 5, B - 3)
    a[rim] = BLK
    a[side & (XX == cx - 40)] = WHT
    a[side & (XX == cx - 43)] = WHT
    # cord grip and the three cores
    gx, gy_ = -31, 17
    im, d = pen(a)
    ent = (cx + gx, y_base + gy_)
    for name, col, wd in (("E", BLK, 2), ("N", BLK, 2), ("L", RED, 4)):
        dx, dy = iso_t(term[name])
        tx, ty = cx + dx, y_base + dy
        mid = {"E": (cx - 4, y_base + 4), "N": (cx - 36, y_base + 2), "L": (cx + 4, y_base + 27)}[name]
        pts = []
        for i in range(21):
            t = i / 20
            pts.append(((1 - t) ** 2 * ent[0] + 2 * t * (1 - t) * mid[0] + t * t * tx,
                        (1 - t) ** 2 * ent[1] + 2 * t * (1 - t) * mid[1] + t * t * ty))
        d.line(pts, fill=WHT, width=wd + 4)
        d.line(pts, fill=col, width=wd)
    for name in term:
        dx, dy = iso_t(term[name])
        tx, ty = cx + dx, y_base + dy
        d.ellipse([tx - 7, ty - 4, tx + 7, ty + 4], fill=WHT, outline=BLK)
        d.line([tx - 3, ty + 1, tx + 3, ty - 1], fill=BLK)
    d.rounded_rectangle([ent[0] - 9, ent[1] - 3, ent[0] + 9, ent[1] + 5], 2, fill=WHT, outline=BLK)
    d.line([ent[0] - 5, ent[1] + 1, ent[0] + 5, ent[1] + 1], fill=BLK)
    a = np.array(im)
    # cap: gloss black
    top, side = put_cyl(y_cap, A, B, h_cap, cx, BLK, BLK)
    ring = ell(y_cap, A - 4, B - 2.5) & ~ell(y_cap, A - 5, B - 3.3)
    a[ring & ((XX < cx - 8) | (YY < y_cap - 6))] = WHT
    ring2 = ell(y_cap, A - 16, B - 9.5) & ~ell(y_cap, A - 17, B - 10.2)
    a[ring2 & hatch("check")] = WHT
    a[side & (XX >= cx - 44) & (XX <= cx - 42)] = WHT              # highlights down the side
    a[side & (XX == cx - 37)] = WHT
    a[side & (XX == cx + 47) & (YY % 2 == 0)] = WHT
    edge_lo = ell(y_cap + h_cap - 3, A, B) & ~ell(y_cap + h_cap - 4, A, B) & side
    a[edge_lo & (XX < cx + 20) & (XX % 2 == 0)] = WHT
    hole = ell(y_cap, 7, 4)
    a[grow(hole, 1) & top] = WHT
    a[hole] = BLK
    # the screw, above
    im, d = pen(a)
    sy = 22
    d.rectangle([cx - 2, sy, cx + 2, sy + 30], fill=WHT, outline=BLK)
    for y in range(sy + 8, sy + 30, 3):
        d.line([cx - 3, y + 1, cx + 3, y - 1], fill=BLK)
    d.ellipse([cx - 9, sy - 5, cx + 9, sy + 5], fill=WHT, outline=BLK)
    d.chord([cx - 9, sy - 2, cx + 9, sy + 8], 0, 180, fill=WHT, outline=BLK)
    d.ellipse([cx - 9, sy - 5, cx + 9, sy + 5], fill=WHT, outline=BLK)
    d.line([cx - 5, sy + 2, cx + 5, sy - 2], fill=BLK, width=2)
    # the words
    f = ImageFont.truetype(INTER, 34)
    tx = 232
    d.text((tx - 2, 60), "942,699", font=f, fill=BLK)
    d.line([tx, 106, tx + 148, 106], fill=BLK, width=2)
    for i, r in enumerate(["U.S. Patent,", "7 December 1909.", "L. H. Baekeland,", "Yonkers, N.Y."]):
        d.text((tx, 116 + i * 16), r, font=U16, fill=BLK)
    for i, r in enumerate(["hard,", "insoluble,", "infusible."]):
        d.text((tx, 198 + i * 16), r, font=U16, fill=BLK)
    a = np.array(im)
    finish(a, 3)


# ------------------------------------------------------------------ 4
def tree():
    a = np.full((H, W), BLK, np.uint8)
    im, d = pen(a)
    words = ["Colorless", "green", "ideas", "sleep", "furiously"]
    f = ImageFont.truetype(INTER, 19)
    gap = 9
    ws = [d.textlength(w, font=f) for w in words]
    x = (W - sum(ws) - gap * 4) / 2
    cxs, xs = [], []
    for w in ws:
        xs.append(x)
        cxs.append(x + w / 2)
        x += w + gap
    yw = 214
    # (label, x, y, children)
    yl = [26, 70, 114, 158]
    npx2 = (cxs[1] + cxs[2]) / 2
    npx = (cxs[0] + npx2) / 2
    vpx = (cxs[3] + cxs[4]) / 2
    sx = (npx + vpx) / 2
    nodes = {
        "S": ("S", sx, yl[0], ["NP1", "VP"]),
        "NP1": ("NP", npx, yl[1], ["A1", "NP2"]),
        "VP": ("VP", vpx, yl[1], ["V", "Adv"]),
        "A1": ("Adj", cxs[0], yl[3], [0]),
        "NP2": ("NP", npx2, yl[2], ["A2", "N"]),
        "A2": ("Adj", cxs[1], yl[3], [1]),
        "N": ("N", cxs[2], yl[3], [2]),
        "V": ("V", cxs[3], yl[3], [3]),
        "Adv": ("Adv", cxs[4], yl[3], [4]),
    }
    for key, (lab, x, y, kids) in nodes.items():
        for k in kids:
            if isinstance(k, int):
                d.line([x, y + 18, cxs[k], yw - 4], fill=WHT)
            else:
                _, x2, y2, _ = nodes[k]
                d.line([x, y + 18, x2, y2 - 2], fill=WHT)
    for key, (lab, x, y, kids) in nodes.items():
        w = len(lab) * 8
        d.rectangle([x - w / 2 - 3, y - 1, x + w / 2 + 2, y + 17], fill=BLK)
        d.text((x - w / 2, y), lab, font=U16, fill=WHT)
    # the sentence: colourless is hollow, green is red
    for i, wd in enumerate(words):
        if i == 0:
            d.text((xs[i], yw), wd, font=f, fill=BLK, stroke_width=1, stroke_fill=WHT)
        else:
            d.text((xs[i], yw), wd, font=f, fill=RED if i == 1 else WHT)
    d.text((xs[0] - 2, yw - 22), "(1)", font=U16, fill=WHT)
    s2 = "(2) *Furiously sleep ideas green colorless."
    a = np.array(im)
    t = Image.new("P", (W, 16), 0)
    td = ImageDraw.Draw(t)
    td.fontmode = "1"
    td.text((0, 0), s2, font=U16, fill=1)
    tm = np.array(t) > 0
    x0 = int(xs[0] - 2)
    sub = a[250:266, x0:W]
    sub[tm[:, :W - x0]] = WHT
    a[250:266, x0:W] = sub
    im, d = pen(a)
    d.text((x0, 276), "N. Chomsky, b. 7 Dec 1928", font=U16, fill=WHT)
    a = np.array(im)
    finish(a, 4)


# ------------------------------------------------------------------ 5
def soundings():
    rng = np.random.default_rng(20261207)
    a = np.zeros((H, W), np.uint8)

    def blob(cx, cy, R, amps):
        th = np.arctan2(YY - cy, XX - cx)
        r = np.hypot(XX - cx, (YY - cy) * 1.15)
        rr = R * (1 + sum(am * np.cos(k * th + ph) for k, am, ph in amps))
        return r < rr

    land = blob(150, 138, 66, [(2, .22, .6), (3, .16, 2.1), (5, .07, 4.0), (7, .04, 1.0)])
    cove = np.hypot((XX - 205) / 1.9, YY - 152) < 20                    # a deep inlet on the east side
    land &= ~cove
    land |= blob(292, 222, 15, [(2, .25, 1.0), (3, .15, .2)])
    # distance to land, by dilation
    dist = np.full((H, W), 999.0)
    cur = land.copy()
    dist[cur] = 0
    for i in range(1, 260):
        nxt = grow(cur, 1)
        dist[nxt & ~cur] = i
        cur = nxt
        if cur.all():
            break
    # sea-bed: deepens off the coast, with a swell of noise and one shoal
    n = np.array(Image.fromarray((rng.random((6, 8)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)) / 255.0
    depth = (dist / 6.0) ** 1.18 * (0.7 + 0.7 * n) + 0.6
    shx, shy = 318, 84
    sh = np.exp(-(((XX - shx) / 26.0) ** 2 + ((YY - shy) / 20.0) ** 2))
    depth = depth * (1 - .96 * sh) + 1.6 * sh
    im, d = pen(a)
    f = ImageFont.truetype(SERIF_I, 13)
    fs = ImageFont.truetype(SERIF_I, 11)
    occ = np.zeros((H, W), bool)
    occ[H - 28:, W - 28:] = True
    placed = []

    def put(x, y, col=BLK, force=False):
        v = depth[y, x]
        if land[y, x] or dist[y, x] < 6:
            return False
        s = str(int(round(v))) if v >= 1 else "½"
        if v < 7.5 and not force and abs(v - round(v)) > .3:
            s = str(int(v))
        w = int(d.textlength(s, font=f))
        x0, y0 = x - w // 2, y - 6
        if x0 < 5 or x0 + w > W - 5 or y0 < 4 or y0 + 12 > H - 4:
            return False
        pad = 2 if v < 5 else 4 if v < 12 else 7 if v < 25 else 10
        if occ[max(0, y0 - pad):y0 + 12 + pad, max(0, x0 - pad - 2):x0 + w + pad + 2].any() and not force:
            return False
        d.text((x0, y0 - 2), s, font=f, fill=col)
        occ[y0:y0 + 12, x0:x0 + w] = True
        placed.append((x, y, v))
        return True

    put(shx, shy, RED, force=True)
    for _ in range(40000):
        put(int(rng.integers(6, W - 6)), int(rng.integers(8, H - 8)))
    # nature of the bottom, here and there
    for x, y, v in placed[1:]:
        if rng.random() < .1 and v > 6:
            q = ["s", "m", "sh", "r", "s"][int(rng.integers(5))]
            w = int(d.textlength(q, font=fs))
            if not occ[y + 5:y + 16, x - 2:x + w + 4].any() and y + 16 < H - 4:
                d.text((x + 1, y + 4), q, font=fs, fill=BLK)
                occ[y + 5:y + 16, x - 2:x + w + 4] = True
    a = np.array(im)
    # the danger line round the shoal: red dots where the bed crosses three fathoms
    ring = (depth < 6.5) & (np.hypot(XX - shx, YY - shy) < 40)
    edge = grow(ring, 3) & ~grow(ring, 2)
    th = np.arctan2(YY - shy, XX - shx)
    dots = edge & ((np.floor(th * 11) % 2) == 0)
    a[dots & ~occ] = RED
    finish(a, 5)


if __name__ == "__main__":
    daphne()
    plough()
    bakelite()
    tree()
    soundings()
    sheet = Image.new("RGB", (W * 2 + 30, H * 3 + 40), (128, 128, 128))
    for i in range(5):
        im = Image.open(os.path.join(OUT, f"{i + 1}.png")).convert("RGB")
        sheet.paste(im, (10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)))
    if len(sys.argv) > 2:
        sheet.save(sys.argv[2])
