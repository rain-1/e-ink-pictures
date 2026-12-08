#!/usr/bin/env python3
"""Five pictures for 2026-12-08 (Tue).  Theme: overhead.

400x300, pure black / white / red.  One red idea per picture, a red seal
with the picture number.

  1  Dans l'oeil   - Georges Melies, b. 8 Dec 1861: the Moon's face (grain)
  2  16            - Sibelius, b. 8 Dec 1865: sixteen swans into the sun
  3  To the lecture- George Boole, d. 8 Dec 1864: the walk in the rain
  4  H12           - Jacques Hadamard, b. 8 Dec 1865: twelve rows, all at odds
  5  La Vague      - Camille Claudel, b. 8 Dec 1864: three bathers, one wave

Run from anywhere:  python3 archive/2026-12-08/generate.py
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
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
U16 = ImageFont.truetype(UNI, 16)
M10 = ImageFont.truetype(MONO, 10)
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


def shrink(m, k=1):
    im = Image.fromarray((m * 255).astype(np.uint8))
    return np.array(im.filter(ImageFilter.MinFilter(2 * k + 1))) > 127


def finish(a, n, sx=W - 22, sy=H - 22, moat=None):
    im = Image.fromarray(a, "P")
    im.putpalette(PAL)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    if moat is not None:
        d.rectangle([sx - 2, sy - 2, sx + 17, sy + 17], fill=moat)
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


def chaikin(pts, n=3, closed=True):
    for _ in range(n):
        out = []
        m = len(pts)
        for i in range(m if closed else m - 1):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % m]
            out += [(0.75 * x0 + 0.25 * x1, 0.75 * y0 + 0.25 * y1),
                    (0.25 * x0 + 0.75 * x1, 0.25 * y0 + 0.75 * y1)]
        pts = out
    return pts


def vnoise(rng, gw, gh):
    g = (rng.random((gh, gw)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g).resize((W, H), Image.BICUBIC), np.float32) / 255


# ------------------------------------------------------------------ 1
def moon():
    rng = np.random.default_rng(1861)
    cx, cy, R = 206, 142, 128
    u, v = (XX - cx) / R, (YY - cy) / R
    r2 = u * u + v * v
    disc = r2 < 1

    def g(x0, y0, sx, sy, amp):
        return amp * np.exp(-((u - x0) / sx) ** 2 - ((v - y0) / sy) ** 2)

    z = np.sqrt(np.clip(1 - r2, 0, 1)) * 0.85
    z += g(0, -0.04, 0.075, 0.2, 0.17) + g(0, 0.2, 0.13, 0.11, 0.34)       # nose
    z += g(-0.14, 0.25, 0.07, 0.06, 0.12) + g(0.14, 0.25, 0.07, 0.06, 0.12)
    z += g(-0.5, 0.2, 0.2, 0.18, 0.22) + g(0.5, 0.2, 0.2, 0.18, 0.22)      # cheeks
    z += g(-0.34, -0.4, 0.2, 0.06, 0.15) + g(0.34, -0.4, 0.2, 0.06, 0.15)  # brows
    z += g(-0.34, -0.2, 0.15, 0.1, -0.15) + g(0.34, -0.2, 0.15, 0.1, -0.15)
    z += g(0.34, -0.19, 0.09, 0.065, 0.13)                                 # the good eye
    z += g(0, 0.46, 0.25, 0.05, 0.11) + g(0, 0.62, 0.2, 0.06, 0.15)        # lips
    z += g(0, 0.83, 0.2, 0.09, 0.13)                                       # chin
    mouth_y = 0.535 + 0.5 * u * u
    z -= 0.16 * np.exp(-((v - mouth_y) / 0.028) ** 2) * (np.abs(u) < 0.36)
    for sgn in (-1, 1):                                                    # folds
        t = np.clip((v - 0.22) / 0.42, 0, 1)
        fx = sgn * (0.2 + 0.24 * t)
        z -= 0.09 * np.exp(-((u - fx) / 0.035) ** 2) * (v > 0.2) * (v < 0.66)
    z += (vnoise(rng, 10, 8) - 0.5) * 0.11 + (vnoise(rng, 26, 20) - 0.5) * 0.045
    gy, gx = np.gradient(z)
    gx, gy = gx * R, gy * R
    nrm = np.sqrt(gx * gx + gy * gy + 1)
    tone = (0.5 * gx + 0.52 * gy + 0.69) / nrm
    tone = np.clip(tone, 0, 1) ** 0.85 * 0.93 + 0.05

    def px(a, b):
        return cx + a * R, cy + b * R

    dark = Image.new("L", (W, H), 0)
    dd = ImageDraw.Draw(dark)
    ex, ey = px(0.35, -0.185)
    dd.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=255)                 # iris
    dd.arc([ex - 19, ey - 13, ex + 19, ey + 13], 195, 345, fill=255, width=2)   # lid
    dd.arc([ex - 20, ey - 10, ex + 20, ey + 16], 20, 160, fill=200, width=1)    # bag
    for sgn, tilt in ((-1, 9), (1, -9)):                                   # brows
        bx, by = px(sgn * 0.34, -0.42)
        dd.line([bx - 26, by + sgn * tilt * 0.5, bx, by - 5, bx + 26, by - sgn * tilt * 0.5],
                fill=255, width=5)
    pts = [px(a, 0.535 + 0.5 * a * a) for a in np.linspace(-0.36, 0.36, 25)]
    dd.line(pts, fill=255, width=3)
    for sgn in (-1, 1):
        nx, ny = px(sgn * 0.07, 0.285)
        dd.ellipse([nx - 5, ny - 3, nx + 5, ny + 3], fill=255)
    dk = np.asarray(dark.filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    tone *= 1 - 0.93 * dk
    ink = (rng.random((H, W)) < tone ** 1.25) & disc
    ink |= disc & (tone > 0.9)
    a = np.full((H, W), BLK, np.uint8)
    a[ink] = WHT
    hx, hy = px(0.37, -0.2)                                                # catch-light
    a[int(hy) - 1:int(hy) + 1, int(hx) - 1:int(hx) + 1] = WHT
    sr = random.Random(8)
    for _ in range(70):                                                    # stars
        x, y = sr.randrange(W), sr.randrange(H)
        if (x - cx) ** 2 + (y - cy) ** 2 > (R + 9) ** 2 and not (y > 272 and (x < 190 or x > 370)):
            a[y, x] = WHT
    # the shell in the other eye
    sx0, sy0 = px(-0.34, -0.19)
    ax, ay = -0.83, -0.56                 # axis, out of the eye
    nx_, ny_ = -ay, ax
    L, rad = 44, 16

    def splash(d, s):
        d.ellipse([(sx0 - 27) * s, (sy0 - 20) * s, (sx0 + 27) * s, (sy0 + 22) * s], fill=255)
        for dx, ln, w in ((-20, 26, 9), (-6, 44, 10), (9, 30, 8), (21, 19, 7), (-27, 12, 7)):
            limb(d, s, [(sx0 + dx, sy0 + 8), (sx0 + dx - 1, sy0 + 12 + ln * 0.6),
                        (sx0 + dx + 1, sy0 + 12 + ln)], [w, w * 0.75, w * 1.15])

    def body(d, s):
        p = [(sx0 + nx_ * rad, sy0 + ny_ * rad), (sx0 - nx_ * rad, sy0 - ny_ * rad),
             (sx0 + ax * L - nx_ * rad, sy0 + ay * L - ny_ * rad),
             (sx0 + ax * L + nx_ * rad, sy0 + ay * L + ny_ * rad)]
        d.polygon([(x * s, y * s) for x, y in p], fill=255)
        d.ellipse([(sx0 - rad) * s, (sy0 - rad) * s, (sx0 + rad) * s, (sy0 + rad) * s], fill=255)

    def cap(d, s, k=1.0):
        ex_, ey_ = sx0 + ax * L, sy0 + ay * L
        pts = []
        for i in range(48):
            th = i / 48 * 2 * math.pi
            pa, pb = math.cos(th) * rad * 0.5 * k, math.sin(th) * rad * k
            pts.append(((ex_ + ax * pa + nx_ * pb) * s, (ey_ + ay * pa + ny_ * pb) * s))
        d.polygon(pts, fill=255)

    sp, bd, cp, cpi = mask(splash), mask(body), mask(cap), mask(lambda d, s: cap(d, s, 0.55))
    shell = bd | cp
    a[grow(sp, 1)] = BLK
    a[sp] = WHT
    a[grow(shell, 2)] = BLK
    a[shell] = RED
    a[cp & ~shrink(cp, 1)] = BLK
    a[cpi & ~shrink(cpi, 1)] = BLK
    for k in (14, 20):                                                    # two bands
        band = mask(lambda d, s: d.line(
            [((sx0 + ax * k + nx_ * rad) * s, (sy0 + ay * k + ny_ * rad) * s),
             ((sx0 + ax * k - nx_ * rad) * s, (sy0 + ay * k - ny_ * rad) * s)], fill=255, width=2 * s))
        a[band & bd & ~cp] = WHT
    im, d = pen(a)
    d.text((8, 280), "Méliès, b. 8 Dec 1861", font=U16, fill=WHT)
    finish(np.array(im), 1)


# ------------------------------------------------------------------ 2
def swan_mask(d, s, x, y, L, ang, phi):
    """A swan in flight, side view, heading +x before rotation by ang."""
    ca, sa = math.cos(ang), math.sin(ang)

    def T(p):
        return (x + (p[0] * ca - p[1] * sa) * L, y + (p[0] * sa + p[1] * ca) * L)

    def poly(pts):
        d.polygon([(a_ * s, b_ * s) for a_, b_ in map(T, pts)], fill=255)

    body = [(0.5 * math.cos(t), 0.19 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)]
    poly(body)
    poly([(-0.42, -0.07), (-0.78, 0.03), (-0.42, 0.09)])                   # tail
    limb(d, s, [T((0.38, -0.02)), T((0.9, -0.07)), T((1.3, -0.1))],
         [0.22 * L, 0.11 * L, 0.09 * L])                                  # neck
    limb(d, s, [T((1.3, -0.1)), T((1.37, -0.095))], [0.15 * L, 0.13 * L])   # head
    poly([(1.37, -0.14), (1.56, -0.07), (1.37, -0.05)])                    # bill
    for off, k in ((0.0, 1.0), (0.13, 0.8)):                               # two wings
        h = -phi * k
        w = [(0.26 + off, -0.04), (0.24 + off, h * 0.5), (0.06 + off, h * 0.92), (-0.26 + off, h * 1.2),
             (-0.3 + off, h * 0.8), (-0.26 + off, h * 0.4), (-0.22 + off, -0.02)]
        poly(chaikin(w, 1))


def swans():
    a = np.full((H, W), RED, np.uint8)
    sun = (XX - 322) ** 2 + (YY - 62) ** 2 < 34 ** 2
    haze = ((XX - 322) ** 2 + (YY - 62) ** 2 < 43 ** 2) & ~sun & ((XX + YY) % 2 == 0)
    a[sun | haze] = WHT

    def bez(t):
        p = [(14, 96), (150, 250), (372, 262), (322, 60)]
        c = [(1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3]
        return tuple(sum(c[k] * p[k][i] for k in range(4)) for i in (0, 1))

    # sixteen, shrinking along the curve; spacing follows size
    Ls = [1.0 * (0.87 ** i) + 0.13 for i in range(16)]
    gaps = [Ls[0] * 0.9] + [Ls[i] * 0.86 + Ls[i + 1] * 1.66 for i in range(15)]
    arc = [bez(t / 2000) for t in range(2001)]
    cum = [0]
    for p, q in zip(arc, arc[1:]):
        cum.append(cum[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    tot = sum(gaps)
    scale = cum[-1] * 0.985 / tot
    Ls = [l * scale for l in Ls]
    gaps = [g * scale for g in gaps]
    rr = random.Random(1915)
    phis = [0.95, -0.8, 0.55, -0.95, 0.9, -0.5, 0.7, -0.9, 0.95, -0.7, 0.6, -0.9, 0.85, -0.6, 0.9, -0.8]
    dist = 0

    def draw_all(d, s):
        nonlocal dist
        dist = 0
        for i in range(16):
            dist += gaps[i]
            j = min(range(len(cum)), key=lambda k: abs(cum[k] - dist))
            x, y = arc[j]
            x2, y2 = arc[min(j + 20, 2000)]
            x1, y1 = arc[max(j - 20, 0)]
            ang = math.atan2(y2 - y1, x2 - x1)
            swan_mask(d, s, x, y, Ls[i], ang, phis[i])

    m = mask(draw_all, 5)
    a[m & ~sun] = WHT
    a[m & sun] = RED
    # the shore
    fr = random.Random(21)
    def shore(d, s):
        d.rectangle([0, 250 * s, W * s, H * s], fill=255)
        x = -6
        while x < W + 6:
            h = fr.choice([10, 14, 19, 25, 31, 12, 16])
            w = 5 + h * 0.36
            for k in range(4):
                yy = 252 - h + k * h / 4
                ww = w * (k + 1) / 4
                d.polygon([(x * s, yy * s), ((x - ww) * s, (yy + h / 4 + 3) * s),
                           ((x + ww) * s, (yy + h / 4 + 3) * s)], fill=255)
            x += fr.choice([7, 9, 12, 15, 21])
    a[mask(shore)] = BLK
    im, d = pen(a)
    d.text((8, 259), "21 April 1915, ten to eleven: 16 swans.", font=U16, fill=WHT)
    d.text((8, 281), "SIBELIUS - SYMPHONY No. 5 - FIRST HEARD 8 DEC 1915", font=M10, fill=WHT)
    finish(np.array(im), 2)


# ------------------------------------------------------------------ 3
def rain():
    rng = random.Random(1864)
    a = np.full((H, W), WHT, np.uint8)
    im, d = pen(a)
    hz = 236
    # the college, far off, seen through it
    col = Image.new("L", (W, H), 0)
    c = ImageDraw.Draw(col)
    c.rectangle([286, 214, 372, hz], fill=255)
    c.polygon([(286, 214), (300, 200), (314, 214)], fill=255)
    c.polygon([(344, 214), (358, 200), (372, 214)], fill=255)
    c.rectangle([322, 186, 338, hz], fill=255)
    for x in (322, 337):
        c.line([x, 178, x, 186], fill=255)
    c.polygon([(322, 186), (330, 172), (338, 186)], fill=255)
    for x in range(292, 370, 9):
        if not 318 < x < 342:
            c.rectangle([x, 221, x + 2, 229], fill=0)
    a = np.array(im)
    a[(np.array(col) > 0) & ((XX + YY) % 2 == 0)] = BLK
    im, d = pen(a)
    # the road and its noughts
    for x in range(0, W, 3):
        d.point((x, hz), fill=BLK)
    pud = []
    for _ in range(60):
        y = rng.randint(hz + 6, 270)
        x = rng.randint(-10, W + 10)
        rx = 5 + (y - hz) * 0.5 + rng.random() * 4
        ry = rx * 0.27
        if any(abs(x - px_) < rx + pr + 5 and abs(y - py_) < 7 for px_, py_, pr in pud):
            continue
        pud.append((x, y, rx))
        d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=WHT, outline=BLK)
        if rng.random() < 0.4:
            d.ellipse([x - rx * 0.5, y - ry * 0.5, x + rx * 0.5, y + ry * 0.5], outline=BLK)
    # the ones
    for _ in range(1500):
        x, y = rng.randint(-10, W + 60), rng.randint(-20, hz)
        ln = rng.randint(8, 19)
        y2 = min(y + ln, hz - 1)
        if y2 > y:
            d.line([x, y, x - (y2 - y) * 0.34, y2], fill=BLK)
    a = np.array(im)

    # the man, leaning into it
    fx, fy = 150, 266

    def man(d, s):
        lean = 0.2
        def P(dx, up, k=1.3):
            return (fx + (dx + up * lean) * k, fy - up * k)
        limb(d, s, [P(-1, 36), P(-12, 17), P(-21, 1)], [9, 7, 5])          # back leg
        limb(d, s, [P(-21, 1), P(-14, 0)], [5, 4])
        limb(d, s, [P(1, 36), P(10, 18), P(9, 0)], [9, 7, 5])              # front leg
        limb(d, s, [P(9, 0), P(17, 0)], [5, 4])
        coat = [P(-7, 62), P(5, 63), P(9, 44), P(7, 30), P(-8, 29), P(-25, 27), P(-14, 46)]
        d.polygon([(x * s, y * s) for x, y in coat], fill=255)
        limb(d, s, [P(0, 59), P(8, 47), P(15, 52)], [7, 6, 5])             # arm, books
        d.polygon([(x * s, y * s) for x, y in [P(11, 57), P(21, 55), P(19, 45), P(9, 47)]], fill=255)
        hx, hy = P(1, 69)
        d.ellipse([(hx - 6) * s, (hy - 6) * s, (hx + 6) * s, (hy + 6) * s], fill=255)
        hat = [P(-6, 74), P(8, 76), P(6, 90), P(-8, 88)]
        d.polygon([(x * s, y * s) for x, y in hat], fill=255)
        limb(d, s, [P(-10, 73), P(13, 76)], [3, 3])

    m = mask(man)
    a[grow(m, 4)] = WHT
    a[m] = BLK
    im, d = pen(a)
    d.rectangle([0, 274, W, H], fill=WHT)
    d.text((8, 279), "G. Boole walks to his lecture, 24 Nov 1864.", font=U16, fill=BLK)
    finish(np.array(im), 3)


# ------------------------------------------------------------------ 4
def hadamard():
    q = 11
    res = {(i * i) % q for i in range(1, q)}
    chi = [0] + [1 if i in res else -1 for i in range(1, q)]
    Sm = np.zeros((12, 12), int)
    Sm[0, 1:] = 1
    Sm[1:, 0] = -1
    for i in range(q):
        for j in range(q):
            Sm[i + 1, j + 1] = chi[(j - i) % q]
    Hm = np.eye(12, dtype=int) + Sm
    assert (Hm @ Hm.T == 12 * np.eye(12, dtype=int)).all()
    ra, rb = 4, 9
    agree = Hm[ra] == Hm[rb]
    assert agree.sum() == 6
    a = np.full((H, W), BLK, np.uint8)
    im, d = pen(a)
    x0, y0, p = 21, 15, 21
    for i in range(12):
        col = RED if i in (ra, rb) else WHT
        for j in range(12):
            cx, cy = x0 + j * p + 10, y0 + i * p + 10
            if Hm[i, j] > 0:
                d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=col)
            else:
                d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=col, width=2)
    for j in range(12):                                                    # the tally
        cx = x0 + j * p + 10
        if agree[j]:
            d.rectangle([cx - 5, 277, cx + 5, 280], fill=RED)
            d.rectangle([cx - 5, 285, cx + 5, 288], fill=RED)
        else:
            d.point([(cx - 4 + k, 283) for k in range(0, 9, 2)], fill=WHT)
    tx = 290
    d.text((tx, 8), "H", font=ImageFont.truetype(INTER, 60), fill=WHT)
    d.text((tx + 48, 44), "12", font=ImageFont.truetype(INTER, 24), fill=WHT)
    d.ellipse([tx, 88, tx + 12, 100], fill=WHT)
    d.text((tx + 17, 86), "+1", font=U16, fill=WHT)
    d.ellipse([tx + 50, 88, tx + 62, 100], outline=WHT, width=2)
    d.text((tx + 67, 86), "−1", font=U16, fill=WHT)
    for k, t in enumerate(["Any two rows", "agree in six", "places and", "differ in six"]):
        d.text((tx, 116 + k * 17), t, font=U16, fill=WHT)
    for k, t in enumerate(["J. Hadamard,", "b. 8 Dec 1865"]):
        d.text((tx, 200 + k * 17), t, font=U16, fill=WHT)
    d.text((tx, 246), "668 x 668 ?", font=M10, fill=WHT)
    d.text((tx, 258), "Nobody knows.", font=M10, fill=WHT)
    finish(np.array(im), 4)


# ------------------------------------------------------------------ 5
def vague():
    rng = np.random.default_rng(1864)
    a = np.full((H, W), WHT, np.uint8)
    outline = [(-20, 320), (-20, 120), (40, 66), (110, 28), (200, 10), (290, 16), (350, 46),
               (378, 92), (366, 132), (340, 104), (300, 74), (240, 64), (186, 84), (152, 128),
               (142, 182), (160, 236), (206, 268), (262, 284), (330, 287), (420, 284), (420, 320)]
    pts = chaikin(outline, 3)

    def wave(d, s):
        d.polygon([(x * s, y * s) for x, y in pts], fill=255)
        fr = random.Random(5)
        # the claws
        for (bx, by, dx, dy, ln) in [(372, 118, -6, 10, 24), (378, 98, 2, 12, 26), (372, 76, 8, 8, 20),
                                     (358, 124, -12, 8, 20), (346, 108, -10, 10, 18), (328, 94, -8, 10, 16),
                                     (306, 78, -6, 9, 14), (360, 56, 9, 5, 15), (284, 70, -5, 8, 12)]:
            mx, my = bx + dx * 0.9, by + dy * 0.9
            ex, ey = bx + dx * 0.9 - 7, by + dy * 0.9 + ln * 0.55
            limb(d, s, [(bx, by), (mx, my), (ex, ey)], [13, 8, 3.5])

    m = mask(wave)
    # onyx: bands that follow the edge
    D = np.zeros((H, W), np.float32)
    cur = m.copy()
    for k in range(120):
        cur = shrink(cur, 1)
        if not cur.any():
            break
        D += cur
    f = D * 0.8 + 16 * vnoise(rng, 7, 5) + 5 * vnoise(rng, 19, 14)
    bands = ((f % 8.5) < 1.25) & (D > 2) & ~((XX > 318) & (YY < 150) & (D < 9))
    thin = ((f % 17) > 12.2) & ((f % 17) < 13.0) & (D > 6) & ((XX + YY) % 2 == 0)
    a[m] = BLK
    a[m & (bands | thin)] = WHT
    # spray
    im, d = pen(a)
    sr = random.Random(64)
    placed = []
    for _ in range(400):
        x, y = sr.randint(232, 392), sr.randint(96, 212)
        r = sr.choice([1, 2, 2, 3, 4])
        if m[max(0, y - r - 4):y + r + 5, max(0, x - r - 4):x + r + 5].any():
            continue
        if y > 150 + (x - 232) * 0.35 or any((x - px) ** 2 + (y - py) ** 2 < (r + pr + 5) ** 2 for px, py, pr in placed):
            continue
        placed.append((x, y, r))
        d.ellipse([x - r, y - r, x + r, y + r], outline=BLK)
        if len(placed) > 34:
            break
    a = np.array(im)

    # three bathers, hand in hand, knees bent
    def bathers(d, s):
        gy = 280
        for xc, kn in ((268, 1), (305, 0), (342, -1)):
            hip = (xc - kn * 3, gy - 27)
            sh = (xc + kn * 2, gy - 46)
            limb(d, s, [sh, hip], [11, 12])
            if kn:
                limb(d, s, [hip, (xc + kn * 9, gy - 14), (xc + kn * 1, gy)], [9, 7, 5])
                limb(d, s, [hip, (xc + kn * 3, gy - 13), (xc - kn * 6, gy)], [9, 7, 5])
            else:
                limb(d, s, [hip, (xc - 9, gy - 13), (xc - 5, gy)], [9, 7, 5])
                limb(d, s, [hip, (xc + 9, gy - 13), (xc + 5, gy)], [9, 7, 5])
            limb(d, s, [sh, (sh[0] - kn * 2, gy - 51)], [5, 5])
            d.ellipse([(sh[0] - kn * 3 - 6) * s, (gy - 62) * s, (sh[0] - kn * 3 + 6) * s, (gy - 50) * s], fill=255)
        # arms, linked
        for (x1, x2) in ((270, 305), (305, 340)):
            mx = (x1 + x2) / 2
            limb(d, s, [(x1, gy - 45), (mx, gy - 34)], [5, 4])
            limb(d, s, [(x2, gy - 45), (mx, gy - 34)], [5, 4])
        limb(d, s, [(270, gy - 45), (255, gy - 36), (250, gy - 26)], [5, 4, 4])
        limb(d, s, [(340, gy - 45), (355, gy - 36), (360, gy - 26)], [5, 4, 4])

    b = mask(bathers)
    a[grow(b, 2)] = WHT
    a[b] = RED
    im, d = pen(a)
    d.rectangle([0, 258, 214, H], fill=BLK)
    d.text((8, 261), "La Vague", font=U16, fill=WHT)
    d.text((8, 279), "C. Claudel, b. 8 Dec 1864", font=U16, fill=WHT)
    finish(np.array(im), 5, moat=WHT)


if __name__ == "__main__":
    moon(); swans(); rain(); hadamard(); vague()
    sheet = Image.new("RGB", (W * 2 + 30, H * 3 + 40), (120, 120, 120))
    for i in range(5):
        im = Image.open(os.path.join(OUT, f"{i + 1}.png")).convert("RGB")
        sheet.paste(im, (10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)))
    if len(sys.argv) > 2:
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(sys.argv[2])
