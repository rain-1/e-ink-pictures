#!/usr/bin/env python3
"""Five plates for 2026-12-05.  400x300, pure black / white / red, no dithering.

House style ("plates"): hard pixels only, tone made from explicit hatch
patterns, Unifont captions, and a small red seal carrying the plate number.

  1  Uncertainty   - Heisenberg, born 5 Dec 1901 (125 years)
  2  Superposition - Steno, died 5 Dec 1686
  3  Snow on snow  - Christina Rossetti, born 5 Dec 1830
  4  Arctic circle - random domino tiling of an Aztec diamond
  5  Analemma      - where the sun is in its figure-eight today
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 400, 300
WHT, BLK, RED = 0, 1, 2
PAL = [255, 255, 255, 0, 0, 0, 255, 0, 0] + [0] * (253 * 3)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

UNI = "/usr/share/fonts/opentype/unifont/unifont.otf"
INTER_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
INTER_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


U16 = font(UNI, 16)


def canvas(bg=WHT):
    im = Image.new("P", (W, H), bg)
    im.putpalette(PAL)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"  # no antialiasing, ever
    return im, d


def seal(d, n, x=W - 22, y=H - 22):
    """The signature: a red chop with the plate number knocked out."""
    d.rectangle([x, y, x + 15, y + 15], fill=RED)
    d.text((x + 4, y), str(n), font=U16, fill=WHT)


def save(im, n):
    a = np.array(im)
    assert a.shape == (H, W) and a.max() <= 2
    im.save(os.path.join(OUT, f"{n}.png"))


def hatch(kind, shape=(H, W)):
    """Boolean ink masks - the only greys this style allows itself."""
    y, x = np.mgrid[0:shape[0], 0:shape[1]]
    if kind == "dots":
        return (x % 4 == 0) & (y % 4 == 0) | (x % 4 == 2) & (y % 4 == 2)
    if kind == "sparse":
        return (x % 8 == 0) & (y % 8 == 0) | (x % 8 == 4) & (y % 8 == 4)
    if kind == "h":
        return y % 3 == 0
    if kind == "diag":
        return (x + y) % 5 == 0
    if kind == "back":
        return (x - y) % 4 == 0
    if kind == "cross":
        return ((x + y) % 6 == 0) | ((x - y) % 6 == 0)
    if kind == "brick":
        row = y // 6
        return (y % 6 == 0) | (((x + 6 * (row % 2)) % 12 == 0))
    if kind == "check":
        return (x + y) % 2 == 0
    if kind == "v":
        return x % 3 == 0
    if kind == "solid":
        return np.ones(shape, bool)
    raise ValueError(kind)


def paint(im, mask, colour):
    a = np.array(im)
    a[mask] = colour
    out = Image.fromarray(a, "P")
    out.putpalette(PAL)
    d = ImageDraw.Draw(out)
    d.fontmode = "1"
    return out, d


# --------------------------------------------------------------------------
# 1. Uncertainty
# --------------------------------------------------------------------------
def plate1():
    im, d = canvas()
    d.text((12, 6), "Δx · Δp ≥ ħ/2", font=font(SERIF_B, 30), fill=BLK)
    d.text((262, 8), "W. Heisenberg", font=U16, fill=BLK)
    d.text((262, 24), "b. 5 XII 1901", font=U16, fill=RED)
    d.line([12, 48, W - 12, 48], fill=BLK)
    d.text((12, 52), "where it is", font=U16, fill=BLK)
    d.text((262, 52), "where it's going", font=U16, fill=RED)

    sig = [0.045, 0.09, 0.18, 0.36, 0.8]  # position spread, in half-widths
    x0, x1, px0, px1 = 12, 236, 262, 388
    for r, s in enumerate(sig):
        cy = 92 + r * 44
        d.line([x0, cy, x1, cy], fill=BLK)
        # wave packet: a carrier under a gaussian envelope
        pts = []
        for px in range(x0, x1 + 1):
            u = (px - (x0 + x1) / 2) / ((x1 - x0) / 2)
            env = math.exp(-u * u / (2 * s * s))
            pts.append((px, cy - 19 * env * math.cos(2 * math.pi * u * 11)))
        d.line(pts, fill=BLK, width=1)
        d.line([(p[0], p[1] + 1) for p in pts], fill=BLK)
        # its momentum distribution: spread is the reciprocal
        sp = 0.045 * 0.8 / s
        base = cy + 18
        for px in range(px0, px1 + 1):
            u = (px - (px0 + px1) / 2) / ((px1 - px0) / 2)
            h = 36 * math.exp(-u * u / (2 * sp * sp))
            if h >= 1:
                d.line([px, base, px, base - h], fill=RED)
        d.line([px0, base, px1, base], fill=BLK)
    # the trade, drawn as one diagonal
    d.line([249, 70, 249, 288], fill=BLK)
    for r in range(5):
        cy = 92 + r * 44
        d.polygon([(245, cy - 3), (253, cy), (245, cy + 3)], fill=BLK)
    seal(d, 1, x=W - 22, y=6)
    save(im, 1)


# --------------------------------------------------------------------------
# 2. Superposition
# --------------------------------------------------------------------------
def plate2():
    rnd = random.Random(1686)
    im, d = canvas()
    xs = np.arange(W)
    fault_top, fault_bot = 250, 205  # fault x at y=0 and y=H
    throw = 26

    def fault_x(y):
        return fault_top + (fault_bot - fault_top) * y / H

    def fold(x, k):
        return (9 * np.sin(x / 61.0 + k * 0.7) + 5 * np.sin(x / 23.0 + k * 1.9)
                + 0.045 * (x - 200))

    tops = [78, 108, 131, 160, 186, 214, 246]
    kinds = ["sparse", "h", "RED", "brick", "diag", "solid", "cross"]
    yy, xx = np.mgrid[0:H, 0:W]
    right = xx > (fault_top + (fault_bot - fault_top) * yy / H)
    a = np.zeros((H, W), np.uint8)
    bound = np.zeros((H, W), bool)
    for i, (t, kind) in enumerate(zip(tops, kinds)):
        top = t + fold(xx, i) + np.where(right, throw, 0)
        nxt = (tops[i + 1] + fold(xx, i + 1) + np.where(right, throw, 0)
               if i + 1 < len(tops) else np.full((H, W), 9999.0))
        m = (yy >= top) & (yy < nxt)
        if kind == "RED":
            a[m] = RED
            a[m & hatch("sparse")] = WHT
        else:
            a[m & hatch(kind)] = BLK
        bound |= np.abs(yy - top) < 1.0
    a[bound] = BLK
    # a white halo then a black line for the fault
    surf = tops[0] + fold(xx, 0) + np.where(right, throw, 0)
    fdist = np.abs(xx - (fault_top + (fault_bot - fault_top) * yy / H))
    below = yy >= surf - 1
    a[(fdist < 3) & below] = WHT
    a[(fdist < 1) & below] = BLK
    im = Image.fromarray(a, "P"); im.putpalette(PAL)
    d = ImageDraw.Draw(im); d.fontmode = "1"

    # glossopetrae: Steno's tongue-stones, shark teeth in the red bed and below
    def tooth(cx, cy, s, rot, col):
        pts = [(-s, -s * 0.9), (s, -s * 0.9), (0, s * 1.5)]
        c, sn = math.cos(rot), math.sin(rot)
        d.polygon([(cx + x * c - y * sn, cy + x * sn + y * c) for x, y in pts],
                  fill=col, outline=BLK)
    for cx, cy, s, rot in [(60, 173, 6, 0.5), (150, 181, 5, -0.9), (318, 207, 6, 2.2),
                           (104, 206, 5, 1.4)]:
        tooth(cx, cy, s, rot, WHT)
    tooth(356, 44, 13, 0.25, RED)
    d.text((300, 72), "glossopetra", font=U16, fill=BLK)

    d.text((10, 4), "SUPERPOSITION", font=font(INTER_BLACK, 26), fill=BLK)
    d.text((10, 34), "what lies beneath was laid down first", font=U16, fill=BLK)
    d.text((10, 50), "Nicolaus Steno  1638 – 5 XII 1686", font=U16, fill=RED)
    seal(d, 2)
    save(im, 2)


# --------------------------------------------------------------------------
# 3. Snow on snow
# --------------------------------------------------------------------------
def plate3():
    rnd = random.Random(1830)
    im, d = canvas(BLK)
    # the drift: a hill of words
    hill = np.array([208 - 34 * math.exp(-((x - 120) / 95.0) ** 2)
                     + 22 * math.exp(-((x - 330) / 70.0) ** 2) * -1
                     + 4 * math.sin(x / 17.0) for x in range(W)])
    yy, xx = np.mgrid[0:H, 0:W]
    ground = yy >= hill[xx]
    txt = Image.new("P", (W, H), WHT)
    td = ImageDraw.Draw(txt); td.fontmode = "1"
    f = font(INTER_BLACK, 19)
    phrase = "snow on snow on "
    red_at = (5, 2)  # one word, somewhere in the pile, remembers the sky
    row = 0
    y = 150
    while y < H:
        x = -rnd.randrange(0, 60)
        k = 0
        while x < W:
            for word in ("snow", "on"):
                col = RED if (row, k) == red_at and word == "snow" else BLK
                td.text((x, y), word, font=f, fill=col)
                x += td.textlength(word + " ", font=f)
            k += 1
        y += 18
        row += 1
    a = np.array(im)
    t = np.array(txt)
    a[ground] = t[ground]
    im = Image.fromarray(a, "P"); im.putpalette(PAL)
    d = ImageDraw.Draw(im); d.fontmode = "1"
    # falling: flakes, and letters that have not landed yet
    for _ in range(420):
        x, y = rnd.randrange(W), rnd.randrange(0, 215)
        if y < hill[x] - 2:
            d.point((x, y), fill=WHT)
            if rnd.random() < 0.18:
                d.point((x + 1, y), fill=WHT); d.point((x, y + 1), fill=WHT)
                d.point((x - 1, y), fill=WHT); d.point((x, y - 1), fill=WHT)
    fl = font(INTER_BOLD, 15)
    for ch, x, y in [("s", 304, 58), ("n", 322, 92), ("o", 296, 120), ("w", 334, 139),
                     ("o", 228, 84), ("n", 248, 126)]:
        d.text((x, y), ch, font=fl, fill=WHT)
    d.text((10, 8), "In the bleak midwinter,", font=U16, fill=WHT)
    d.text((10, 24), "frosty wind made moan,", font=U16, fill=WHT)
    d.text((10, 40), "earth stood hard as iron,", font=U16, fill=WHT)
    d.text((10, 56), "water like a stone;", font=U16, fill=WHT)
    d.text((10, 76), "snow had fallen,", font=U16, fill=RED)
    d.text((304, 8), "C. Rossetti", font=U16, fill=WHT)
    d.text((288, 24), "b. 5 XII 1830", font=U16, fill=WHT)
    d.rectangle([W - 26, H - 26, W - 1, H - 1], fill=WHT)
    seal(d, 3)
    save(im, 3)


# --------------------------------------------------------------------------
# 4. Arctic circle
# --------------------------------------------------------------------------
def aztec(n, rnd):
    """Uniform random domino tiling of the order-n Aztec diamond by domino
    shuffling.  Returns {(row, col): direction} for both cells of every domino,
    on a 2n x 2n grid.  Directions: N/S for horizontal, E/W for vertical."""
    doms = []  # (r, c, dir) = top-left cell of each domino

    def inside(r, c, k):
        return abs(r - k + 0.5) + abs(c - k + 0.5) <= k

    for k in range(1, n + 1):
        # 1 embed the previous diamond in the bigger grid
        doms = [(r + 1, c + 1, t) for r, c, t in doms]
        occ = {}
        for r, c, t in doms:
            occ[(r, c)] = t
        # 2 destroy pairs that would walk into each other
        dead = set()
        for r, c, t in doms:
            if t == "S" and occ.get((r + 1, c)) == "N":
                dead.add((r, c)); dead.add((r + 1, c))
            if t == "E" and occ.get((r, c + 1)) == "W":
                dead.add((r, c)); dead.add((r, c + 1))
        mv = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
        # 3 slide the survivors
        doms = [(r + mv[t][0], c + mv[t][1], t) for r, c, t in doms if (r, c) not in dead]
        filled = set()
        for r, c, t in doms:
            cells = [(r, c), (r, c + 1)] if t in "NS" else [(r, c), (r + 1, c)]
            for cell in cells:
                assert cell not in filled and inside(*cell, k)
                filled.add(cell)
        # 4 create: the holes are 2x2 blocks; fill each with a coin flip
        for r in range(2 * k):
            for c in range(2 * k):
                if inside(r, c, k) and (r, c) not in filled:
                    block = [(r, c), (r, c + 1), (r + 1, c), (r + 1, c + 1)]
                    assert all(inside(*b, k) and b not in filled for b in block)
                    filled.update(block)
                    if rnd.random() < 0.5:
                        doms += [(r, c, "N"), (r + 1, c, "S")]
                    else:
                        doms += [(r, c, "W"), (r, c + 1, "E")]
    assert len(doms) == n * (n + 1)
    return doms


def plate4():
    rnd = random.Random(20261205)
    n, s = 47, 3
    doms = aztec(n, rnd)
    im, d = canvas()
    ox, oy = 8, (H - 2 * n * s) // 2
    a = np.array(im)
    chk = hatch("check")
    for r, c, t in doms:
        x, y = ox + c * s, oy + r * s
        if t in "NS":
            sl = (slice(y, y + s - 1), slice(x, x + 2 * s - 1))
        else:
            sl = (slice(y, y + 2 * s - 1), slice(x, x + s - 1))
        if t == "N":
            a[sl] = BLK
        elif t == "S":
            a[sl] = RED
        elif t == "E":
            a[sl] = np.where(chk[sl], BLK, WHT)
        else:  # W: a short tick, the lightest tone
            a[y + 1:y + 4, x] = BLK
    im = Image.fromarray(a, "P"); im.putpalette(PAL)
    d = ImageDraw.Draw(im); d.fontmode = "1"
    # outline of the diamond's staircase
    k = n
    for r in range(2 * n):
        cs = [c for c in range(2 * n) if abs(r - k + 0.5) + abs(c - k + 0.5) <= k]
        x0, x1, y = ox + cs[0] * s - 2, ox + (cs[-1] + 1) * s, oy + r * s
        d.line([x0, y - 1, x0, y + s - 1], fill=BLK)
        d.line([x1, y - 1, x1, y + s - 1], fill=BLK)
    tx = 300
    f = font(INTER_BLACK, 22)
    d.text((tx, 10), "ARCTIC", font=f, fill=BLK)
    d.text((tx, 34), "CIRCLE", font=f, fill=RED)
    lines = ["2256", "dominoes", "laid at", "random.", "", "The four", "corners", "freeze", "anyway.",
             "", "Inside the", "circle:", "weather."]
    for i, ln in enumerate(lines):
        d.text((tx, 66 + i * 16), ln, font=U16, fill=BLK)
    seal(d, 4)
    save(im, 4)


# --------------------------------------------------------------------------
# 5. Analemma
# --------------------------------------------------------------------------
def sun(N):
    """Equation of time (minutes, + = sundial ahead of clock) and declination
    (degrees) for day-of-year N.  Spencer's Fourier series."""
    g = 2 * math.pi * (N - 1) / 365.0
    eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = math.degrees(0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g)
                       - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g)
                       - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    return eot, dec


def plate5():
    im, d = canvas()
    cx, cy = 122, 150
    sx, sy = 5.6, 5.5  # px per minute, px per degree

    def xy(N):
        e, de = sun(N)
        return cx + e * sx, cy - de * sy

    # axes: the mean sun's meridian, and the equator
    for y in range(8, H - 8, 4):
        d.point((cx, y), fill=BLK)
    for x in range(14, 232, 4):
        d.point((x, cy), fill=BLK)
    # one mark a day; the first of each month gets a bar and a name
    months = [("J", 1), ("F", 32), ("M", 60), ("A", 91), ("M", 121), ("J", 152),
              ("J", 182), ("A", 213), ("S", 244), ("O", 274), ("N", 305), ("D", 335)]
    for N in range(1, 366):
        x, y = xy(N)
        d.rectangle([x - 1, y - 1, x, y], fill=BLK)
    for name, N in months:
        x, y = xy(N)
        x2, y2 = xy(N + 1)
        dx, dy = x2 - x, y2 - y
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        # push labels outward from the curve's own centre line
        ex, _ = sun(N)
        if (x - cx) * nx < 0:
            nx, ny = -nx, -ny
        d.line([x - nx * 4, y - ny * 4, x + nx * 4, y + ny * 4], fill=BLK, width=2)
        d.text((x + nx * 13 - 4, y + ny * 11 - 8), name, font=U16, fill=BLK)
    # today
    N = 339
    e, de = sun(N)
    x, y = xy(N)
    d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED)
    d.ellipse([x - 10, y - 10, x + 10, y + 10], outline=RED)
    d.line([x + 11, y, 246, y], fill=RED)
    tx = 250
    d.text((tx, 10), "ANALEMMA", font=font(INTER_BLACK, 21), fill=BLK)
    d.text((tx, 40), "the sun at clock", font=U16, fill=BLK)
    d.text((tx, 56), "noon, every day", font=U16, fill=BLK)
    d.text((tx, 72), "of the year", font=U16, fill=BLK)
    ly = int(y) - 96
    d.text((tx, ly), "5 DEC", font=font(INTER_BLACK, 20), fill=RED)
    d.text((tx, ly + 24), f"sun {e:.0f} min fast", font=U16, fill=BLK)
    d.text((tx, ly + 40), f"and {abs(de):.0f}° south", font=U16, fill=BLK)
    d.text((tx, ly + 60), "16 days to the", font=U16, fill=BLK)
    d.text((tx, ly + 76), "turn at the foot", font=U16, fill=BLK)
    d.text((14, cy - 17), "slow", font=U16, fill=BLK)
    d.text((196, cy - 17), "fast", font=U16, fill=BLK)
    seal(d, 5)
    save(im, 5)


if __name__ == "__main__":
    for p in (plate1, plate2, plate3, plate4, plate5):
        p()
    print("ok", OUT)
