#!/usr/bin/env python3
"""2026-11-30 (Mon) - five pictures for a 400x300 black/white/red e-ink panel.

Theme: in and out.
  1. The Palace      - the Crystal Palace alight, Sydenham, Monday 30 Nov 1936
  2. La Rotonda      - Palladio (b. 30 Nov 1508): the plan, silent
  3. 0-0             - Scotland v England, Partick, 30 Nov 1872
  4. 12:46           - the Sylacauga meteorite, 30 Nov 1954, in section
  5. One lap         - Mark Twain (b. 30 Nov 1835) as one orbit of Halley's comet

Run from the repo root:  python3 archive/2026-11-30/generate.py
Needs only numpy + pillow.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 400, 300
BLACK, WHITE, RED = (0, 0, 0), (255, 255, 255), (255, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

DJ = "/usr/share/fonts/truetype/dejavu/"
MONO = DJ + "DejaVuSansMono.ttf"
SANSB = DJ + "DejaVuSans-Bold.ttf"
SANS = DJ + "DejaVuSans.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Black.otf"


def font(path, size):
    return ImageFont.truetype(path, size)


def snap(img):
    """Force every pixel to the nearest of the three inks."""
    a = np.asarray(img.convert("RGB")).astype(int)
    inks = np.array([BLACK, WHITE, RED])
    d = ((a[:, :, None, :] - inks[None, None]) ** 2).sum(-1)
    return Image.fromarray(inks[d.argmin(-1)].astype(np.uint8), "RGB")


def save(img, n):
    img = snap(img)
    pal = Image.new("P", (1, 1))
    pal.putpalette(list(BLACK) + list(WHITE) + list(RED) + [0] * (253 * 3))
    out = img.quantize(palette=pal, dither=Image.Dither.NONE)
    for d in (HERE, os.path.join(ROOT, "images")):
        os.makedirs(d, exist_ok=True)
        out.save(os.path.join(d, f"{n}.png"))


def draw1(img):
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    return d


def ctext(d, y, s, f, fill, cx=W // 2):
    d.text((cx, y), s, font=f, fill=fill, anchor="mm")


# ---------------------------------------------------------------- 1. Palace
def palace():
    rng = np.random.default_rng(1936)
    yy, xx = np.mgrid[0:H, 0:W]
    G = 226
    bld = np.zeros((H, W), bool)

    def rect(m, x0, x1, y0, y1):
        m[y0:y1, x0:x1] = True

    rect(bld, 40, 360, 190, G)          # three stepped tiers
    rect(bld, 56, 344, 162, 190)
    rect(bld, 72, 328, 126, 162)        # nave and its vault, seen side-on
    rect(bld, 168, 232, 98, 126)        # central transept
    arch_c = ((xx - 200) ** 2 + (yy - 98) ** 2 < 32 ** 2) & (yy <= 98)
    bld |= arch_c
    arch_e = np.zeros_like(bld)
    for cx in (88, 312):                # end transepts
        rect(bld, cx - 16, cx + 16, 112, 126)
        arch_e |= ((xx - cx) ** 2 + (yy - 112) ** 2 < 16 ** 2) & (yy <= 112)
    bld |= arch_e

    # the fire: strongest a little left of the centre transept
    F = np.exp(-((xx - 192) / 84.0) ** 2)
    cell = rng.random((40, 60))[np.clip((G - 1 - yy) // 12, 0, 39), np.clip((xx - 40) // 8, 0, 59)]
    L = F * 1.18 + (cell - 0.5) * 0.36

    img = Image.new("RGB", (W, H), BLACK)
    d = draw1(img)

    # flames behind the roofline
    top = np.where(bld.any(0), bld.argmax(0), G)
    for i in range(54):
        bx = int(np.clip(rng.normal(194, 50), 78, 322))
        f = math.exp(-((bx - 192) / 84.0) ** 2)
        h = 22 + f * rng.uniform(40, 112)
        w = rng.uniform(6, 15)
        lean = rng.uniform(-0.12, 0.42)
        ph = rng.uniform(0, 6.28)
        by = top[bx] + 14
        for col, kh, kw in ((RED, 1.0, 1.0), (WHITE, 0.5, 0.42)):
            if col == WHITE and h < 84:
                continue
            lft, rgt = [], []
            for k in range(25):
                t = k / 24
                cxp = bx + lean * h * kh * t + 4 * math.sin(t * 5 + ph) * t
                hw = w * kw * (1 - t) ** 0.75 * (0.75 + 0.25 * math.sin(t * 9 + ph))
                y = by - h * kh * t
                lft.append((cxp - hw, y))
                rgt.append((cxp + hw, y))
            d.polygon(lft + rgt[::-1], fill=col)
    a = np.array(img)

    # sparks and lit smoke above
    roof = top[None, :].repeat(H, 0)
    T = 0.16 * np.exp(-((xx - 226) / 120.0) ** 2) * np.exp(-np.clip(roof - yy, 0, None) / 62.0)
    sp = (rng.random((H, W)) < T) & (yy < roof) & (a.sum(-1) == 0)
    a[sp] = WHITE

    # the glass
    bar_r = (((xx - 40) % 8) == 0) | (((G - yy) % 12) == 0)
    ang = np.degrees(np.arctan2(98 - yy, xx - 200))
    rr = np.hypot(xx - 200, yy - 98)
    fan = (np.abs(((ang + 7.5) % 15) - 7.5) * rr * math.pi / 180 < 0.6) | (np.abs(rr - 16) < 0.7)
    bar = np.where(arch_c, fan, bar_r)
    for cx in (88, 312):
        ang2 = np.degrees(np.arctan2(112 - yy, xx - cx))
        r2 = np.hypot(xx - cx, yy - 112)
        fan2 = np.abs(((ang2 + 15) % 30) - 15) * r2 * math.pi / 180 < 0.6
        m = ((xx - cx) ** 2 + (yy - 112) ** 2 < 16 ** 2) & (yy <= 112)
        bar = np.where(m, fan2, bar)
    lit = L > 0.60
    mid = (L > 0.36) & ~lit
    low = (L > 0.20) & ~lit & ~mid
    pane = np.zeros((H, W, 3), np.uint8)
    pane[lit] = WHITE
    hot = lit & (cell < 0.30 * F + 0.02)
    pane[hot] = RED
    pane[mid & ((xx + yy) % 2 == 0)] = WHITE
    pane[low & (xx % 4 == 1) & (yy % 4 == 1)] = WHITE
    dim = ~(lit | mid)
    pane[bar & ~dim] = BLACK
    pane[bar & dim & ((xx + yy) % 2 == 0)] = WHITE
    a[bld] = pane[bld]
    er = bld.copy()
    er[1:-1, 1:-1] = bld[1:-1, 1:-1] & bld[:-2, 1:-1] & bld[2:, 1:-1] & bld[1:-1, :-2] & bld[1:-1, 2:]
    edge = bld & ~er
    a[edge & (F > 0.33)] = BLACK
    a[edge & (F <= 0.33)] = WHITE

    # the two water towers: they stood
    for tx, side in ((16, 1), (372, -1)):
        a[66:G, tx:tx + 12] = BLACK
        a[66:G, tx] = WHITE
        a[66:G, tx + 11] = WHITE
        a[66, tx:tx + 12] = WHITE
        a[60:66, tx - 2:tx + 14] = WHITE
        a[52:60, tx + 3:tx + 9] = WHITE
        a[44:52, tx + 5:tx + 7] = WHITE
        for y in range(78, G, 12):
            a[y, tx + 1:tx + 11:2] = WHITE
        lx = tx + 9 if side == 1 else tx + 2      # the edge facing the fire
        a[66:G, lx:lx + 1] = WHITE

    # terraces, with the glow lying on them
    a[G, 8:392] = WHITE
    gl = (rng.random((H, W)) < 0.62 * F * np.exp(-(yy - G) / 13.0)) & (yy > G + 1) & (yy % 2 == 0) & (yy < G + 34)
    a[gl] = WHITE
    for y, x0, x1 in ((G + 12, 28, 372), (G + 25, 50, 350)):
        a[y, x0:x1:3] = WHITE

    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    f = font(MONO, 10)
    ctext(d, 272, "THE CRYSTAL PALACE, SYDENHAM HILL", f, WHITE)
    ctext(d, 286, "MONDAY 30 NOVEMBER 1936 . BOTH TOWERS STOOD", f, WHITE)
    save(img, 1)


# ---------------------------------------------------------------- 2. Rotonda
def rotonda():
    S = 3
    u = 2.42 * S
    cx, cy = W * S / 2, H * S / 2
    img = Image.new("RGB", (W * S, H * S), WHITE)
    d = ImageDraw.Draw(img)

    def rot(x, y, k):
        for _ in range(k % 4):
            x, y = -y, x
        return x, y

    def P(x, y, k=0):
        x, y = rot(x, y, k)
        return (cx + x * u, cy - y * u)

    def box(x0, y0, x1, y1, col, k=0):
        a, b = P(x0, y0, k), P(x1, y1, k)
        d.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])], fill=col)

    def poly(pts, col, k=0):
        d.polygon([P(x, y, k) for x, y in pts], fill=col)

    def disc(r, col, x=0, y=0, k=0):
        px, py = P(x, y, k)
        d.ellipse([px - r * u, py - r * u, px + r * u, py + r * u], fill=col)

    O = 34.5
    box(-O, -O, O, O, BLACK)
    for sx in (1, -1):
        for sy in (1, -1):
            def q(x0, y0, x1, y1, col=WHITE):
                box(sx * x0, sy * y0, sx * x1, sy * y1, col)
            q(19, 8, 32.5, 32.5)            # the large room
            q(4.6, 22.5, 17.4, 32.5)        # the small room
            q(17.4, 26, 19, 29.5)           # door between them
            q(2.8, 26, 4.6, 29.5)           # door to the entrance passage
            q(23.5, 2.8, 27.5, 8)           # door to the cross passage
            q(32.5, 12, 34.5, 15.5)         # windows
            q(32.5, 24, 34.5, 27.5)
            q(24, 32.5, 27.5, 34.5)
            q(9.3, 32.5, 12.7, 34.5)
            tri = [(6.2, 20.8), (17.4, 20.8), (17.4, 9.2)]
            d.polygon([P(sx * x, sy * y) for x, y in tri], fill=WHITE)
            for t in (0.2, 0.4, 0.6, 0.8):   # winders
                hx = 6.2 + (17.4 - 6.2) * t
                hy = 20.8 + (9.2 - 20.8) * t
                d.line([P(sx * 17.4, sy * 20.8), P(sx * hx, sy * hy)], fill=BLACK, width=2)
    box(-2.8, -O, 2.8, O, WHITE)           # the four passages
    box(-O, -2.8, O, 2.8, WHITE)
    disc(16.6, BLACK)
    disc(15, RED)
    for k in range(4):
        box(-2.3, 14.2, 2.3, 17.2, RED, k)
    disc(1.1, WHITE)                        # the drain at the centre of the hall floor

    for k in range(4):                      # porticoes and stairs
        for s in (1, -1):
            box(s * 12.6, O, s * 14.6, 43.5, BLACK, k)
            box(s * 12.4, 37.2, s * 14.8, 40.6, WHITE, k)
            box(s * 12.6, 47.2, s * 15.4, 59.5, BLACK, k)
            for xc in (2.7, 8.1, 13.6):
                disc(1.25, BLACK, s * xc, 45.6, k)
        d.line([P(-15.4, 47.2, k), P(15.4, 47.2, k)], fill=BLACK, width=3)
        for i in range(1, 9):
            y = 47.2 + i * 1.52
            d.line([P(-12.6, y, k), P(12.6, y, k)], fill=BLACK, width=3)

    img = snap(img.resize((W, H), Image.LANCZOS))
    a = np.array(img)
    # the circle that touches every corner and every portico
    R = O * math.sqrt(2) * 2.42
    n = 150
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        x = int(round(W / 2 + R * math.cos(t)))
        y = int(round(H / 2 + R * math.sin(t)))
        a[y:y + 2, x:x + 2] = RED
    save(Image.fromarray(a, "RGB"), 2)


# ---------------------------------------------------------------- 3. 0-0
def nilnil():
    img = Image.new("RGB", (W, H), RED)
    d = draw1(img)
    f = font(INTER, 176)
    zb = d.textbbox((0, 0), "0", font=f)
    zw, zh = zb[2] - zb[0], zb[3] - zb[1]
    gap = 66
    x0 = (W - (2 * zw + gap)) // 2
    ytop = 54
    for x in (x0, x0 + zw + gap):
        d.text((x - zb[0], ytop - zb[1]), "0", font=f, fill=WHITE)
    ym = ytop + zh // 2
    d.rectangle([x0 + zw + 13, ym - 11, x0 + zw + gap - 14, ym + 11], fill=BLACK)
    fb = font(SANSB, 14)
    d.text((x0 + zw // 2, 30), "SCOTLAND", font=fb, fill=WHITE, anchor="mm")
    d.text((x0 + zw + gap + zw // 2, 30), "ENGLAND", font=fb, fill=WHITE, anchor="mm")
    fm = font(MONO, 10)
    ctext(d, 252, "HAMILTON CRESCENT, PARTICK . SATURDAY 30 NOVEMBER 1872", fm, WHITE)
    ctext(d, 266, "THE FIRST INTERNATIONAL . 4,000 WATCHED", fm, WHITE)
    d.line([(x0, 278), (x0 + 2 * zw + gap, 278)], fill=BLACK)
    save(img, 3)


# ---------------------------------------------------------------- 4. 12:46
def dashed(d, pts, col, on=6, off=4, width=2):
    acc, draw = 0.0, True
    for (xa, ya), (xb, yb) in zip(pts[:-1], pts[1:]):
        seg = math.hypot(xb - xa, yb - ya)
        pos = 0.0
        while pos < seg:
            lim = on if draw else off
            step = min(lim - acc, seg - pos)
            if draw:
                t0, t1 = pos / seg, (pos + step) / seg
                d.line([(xa + (xb - xa) * t0, ya + (yb - ya) * t0),
                        (xa + (xb - xa) * t1, ya + (yb - ya) * t1)], fill=col, width=width)
            pos += step
            acc += step
            if acc >= lim - 1e-6:
                acc, draw = 0.0, not draw


def sylacauga():
    rng = np.random.default_rng(1954)
    img = Image.new("RGB", (W, H), WHITE)
    d = draw1(img)
    FL, CE = 232, 132                       # floor and ceiling
    ap, el, er_ = (200, 62), (52, 136), (348, 136)
    # roof and attic, walls, room: one black mass
    d.polygon([ap, el, er_], fill=BLACK)
    d.rectangle([70, 132, 330, FL + 6], fill=BLACK)
    d.rectangle([266, 62, 280, 104], fill=BLACK)            # chimney
    d.rectangle([263, 58, 283, 63], fill=BLACK)
    # ground
    d.line([(0, FL + 7), (W, FL + 7)], fill=BLACK)
    for x in range(-10, W, 9):
        if not (64 < x < 330):
            d.line([(x, FL + 16), (x + 8, FL + 8)], fill=BLACK)
    for px in (84, 200, 310):                                # brick piers under the floor
        d.rectangle([px - 5, FL + 7, px + 5, FL + 13], fill=BLACK)
    # ceiling joist line and the two holes
    d.line([(76, CE), (324, CE)], fill=WHITE)
    d.line([(76, CE + 3), (324, CE + 3)], fill=WHITE)
    # trajectory
    p0, p_roof, p_ceil, p_radio = (98, 4), (148, 89), (172, 133), (197, 178)
    slope = (136 - 62) / (200 - 52.0)
    # hole in the roof: bite out of the black, ragged
    hole = [(139, 96), (143, 88), (147, 91), (151, 83), (156, 86), (160, 80), (160, 73), (139, 85)]
    d.polygon(hole, fill=WHITE)
    d.rectangle([164, CE - 1, 181, CE + 4], fill=BLACK)      # hole in the ceiling
    for x, y, x2, y2 in ((164, CE + 1, 160, CE + 9), (181, CE + 1, 186, CE + 8), (170, CE + 4, 169, CE + 10)):
        d.line([(x, y), (x2, y2)], fill=WHITE)
    a = np.array(img)
    # daylight falling through both holes
    yy, xx = np.mgrid[0:H, 0:W]
    t = (yy - 84) / float(FL - 84)
    cxs = 150 + (yy - 84) * (24.0 / 44.0)
    half = 8 + 26 * np.clip(t, 0, 1)
    shaft = (np.abs(xx - cxs) < half) & (yy > 84) & (yy < FL)
    dens = 0.34 * (1 - 0.55 * np.clip(t, 0, 1)) * (1 - (np.abs(xx - cxs) / half) ** 2).clip(0, 1)
    m = shaft & (rng.random((H, W)) < dens) & (a.sum(-1) == 0)
    a[m] = WHITE
    img = Image.fromarray(a, "RGB")
    d = draw1(img)

    # --- furniture in white line
    # floor lamp
    d.line([(104, FL), (104, 172)], fill=WHITE)
    d.line([(96, FL), (112, FL)], fill=WHITE, width=2)
    d.polygon([(97, 156), (111, 156), (116, 174), (92, 174)], outline=WHITE)
    # rug
    for x in range(120, 226, 4):
        d.point((x, FL - 1), fill=WHITE)
    # the console radio, its top stove in
    rx0, rx1, ry0 = 184, 216, 178
    d.rectangle([rx0, ry0, rx1, FL - 4], fill=BLACK, outline=WHITE)
    d.line([(rx0 + 3, FL - 4), (rx0 + 3, FL)], fill=WHITE)
    d.line([(rx1 - 3, FL - 4), (rx1 - 3, FL)], fill=WHITE)
    d.ellipse([193, 184, 207, 198], outline=WHITE)
    d.line([(200, 191), (204, 187)], fill=WHITE)
    for x in range(190, 212, 3):
        d.line([(x, 204), (x, 222)], fill=WHITE)
    d.polygon([(190, ry0 - 1), (194, ry0 + 5), (198, ry0 + 1), (202, ry0 + 6), (206, ry0 - 1)], fill=BLACK)
    d.line([(190, ry0), (194, ry0 + 5), (198, ry0 + 1), (202, ry0 + 6), (206, ry0)], fill=WHITE)
    for x, y, x2, y2 in ((188, 172, 184, 166), (206, 171, 211, 164), (197, 170, 197, 164)):
        d.line([(x, y), (x2, y2)], fill=WHITE)
    # the couch, long side on
    cx0, cx1 = 236, 320
    d.rounded_rectangle([cx0 + 4, 186, cx1 - 4, 224], radius=7, outline=WHITE)   # back
    d.rectangle([cx0 + 5, 211, cx1 - 5, 224], fill=BLACK)
    d.line([(cx0 + 6, 211), (cx1 - 6, 211)], fill=WHITE)                          # seat
    d.rectangle([cx0 + 6, 221, cx1 - 6, 225], outline=WHITE, fill=BLACK)
    for x in (cx0, cx1 - 12):
        d.rounded_rectangle([x, 197, x + 12, 226], radius=4, outline=WHITE, fill=BLACK)
    for x in (cx0 + 4, cx1 - 6):
        d.line([(x, 226), (x, FL)], fill=WHITE, width=2)
    # Mrs Hodges, dozing under quilts
    d.ellipse([250, 201, 266, 211], outline=WHITE, fill=BLACK)                    # pillow
    d.ellipse([254, 194, 264, 204], fill=WHITE)                                   # head
    quilt = [(263, 211), (264, 203), (272, 199), (282, 196), (292, 199), (300, 201), (305, 197), (309, 200), (309, 211)]
    qm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(qm).polygon(quilt, fill=255)
    q = np.array(qm) > 0
    a = np.array(img)
    yy, xx = np.mgrid[0:H, 0:W]
    chk = (((xx - 263) // 4 + (yy - 195) // 4) % 2 == 0)
    a[q & chk] = WHITE
    a[q & ~chk] = BLACK
    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    d.line(quilt, fill=WHITE)
    # window on the far wall, with a blind
    d.rectangle([286, 146, 312, 176], outline=WHITE)
    d.line([(286, 158), (312, 158)], fill=WHITE)
    d.line([(299, 158), (299, 176)], fill=WHITE)

    # --- the path: through the roof, off the radio, onto the sleeper
    dashed(d, [p0, p_roof, p_ceil, p_radio], RED, on=7, off=4, width=2)
    hit = (284, 193)
    arc = []
    for i in range(21):
        s = i / 20.0
        x = p_radio[0] + (hit[0] - p_radio[0]) * s
        y = p_radio[1] + (hit[1] - p_radio[1]) * s - 34 * 4 * s * (1 - s)
        arc.append((x, y))
    dashed(d, arc, RED, on=5, off=4, width=2)
    rock = [(279, 188), (284, 185), (290, 187), (292, 192), (288, 196), (281, 195)]
    d.polygon([(x + (1 if x > 285 else -1) * 2, y + (2 if y > 190 else -2)) for x, y in rock], fill=BLACK)
    d.polygon(rock, fill=RED)
    # the smoke it left in the sky
    a = np.array(img)
    yy, xx = np.mgrid[0:H, 0:W]
    ax = p0[0] + (yy - p0[1]) * (p_roof[0] - p0[0]) / float(p_roof[1] - p0[1])
    dist = xx - ax
    puff = (dist > 3) & (dist < 22) & (yy < 70) & (rng.random((H, W)) < 0.20 * np.exp(-(dist - 3) / 7.0) * (1 - yy / 90.0))
    puff &= (a.sum(-1) == 765)
    a[puff] = BLACK
    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    f = font(MONO, 10)
    d.text((W - 12, 16), "12:46", font=font(INTER, 30), fill=BLACK, anchor="ra")
    d.text((W - 13, 52), "30 NOV 1954", font=f, fill=BLACK, anchor="ra")
    ctext(d, 264, "OAK GROVE, NEAR SYLACAUGA, ALABAMA", f, BLACK)
    ctext(d, 278, "THROUGH THE ROOF, OFF THE RADIO, ONTO ANN HODGES", f, BLACK)
    ctext(d, 292, "3.86 KG . SHE KEPT IT", f, BLACK)
    save(img, 4)


# ---------------------------------------------------------------- 5. One lap
def one_lap():
    img = Image.new("RGB", (W, H), BLACK)
    d = draw1(img)
    A_AU, ECC = 17.83, 0.967
    PERIOD = 74.42                         # 16 Nov 1835 -> 20 Apr 1910, in years
    s = 10.2                               # px per AU
    sun = (48.0, 238.0)
    phi = math.radians(25)
    a_ = A_AU * s
    b_ = a_ * math.sqrt(1 - ECC ** 2)

    def pos(E):
        x = a_ * (math.cos(E) - ECC)       # perihelion along +x in the orbit's own frame
        y = b_ * math.sin(E)
        # perihelion points down-left on the panel; outbound leg on the upper side
        ux, uy = -math.cos(phi), math.sin(phi)
        vx, vy = -math.sin(phi), -math.cos(phi)
        return (sun[0] + x * ux + y * vx, sun[1] + x * uy + y * vy)

    def kepler(M):
        E = math.pi if ECC > 0.8 else M
        for _ in range(60):
            E -= (E - ECC * math.sin(E) - M) / (1 - ECC * math.cos(E))
        return E

    # planets' distances, as dotted arcs round the Sun
    a = np.array(img)
    for r_au in (5.20, 9.55, 19.2, 30.1):
        r = r_au * s
        n = int(2 * math.pi * r / 5)
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = int(round(sun[0] + r * math.cos(t))), int(round(sun[1] + r * math.sin(t)))
            if 0 <= x < W and 0 <= y < H:
                a[y, x] = WHITE
    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    fs = font(SANS, 13)
    for r_au, sym in ((5.20, "♃"), (9.55, "♄"), (19.2, "♅"), (30.1, "♆")):
        r = r_au * s
        t = math.radians(-90 if r_au < 6 else 7.5)   # Jupiter's sign goes above: the return leg runs through the other spot
        x, y = sun[0] + r * math.cos(t), sun[1] + r * math.sin(t)
        d.rectangle([x - 8, y - 8, x + 8, y + 8], fill=BLACK)
        d.text((x, y), sym, font=fs, fill=WHITE, anchor="mm")

    # the orbit
    pts = [pos(2 * math.pi * i / 1400) for i in range(1401)]
    d.line(pts, fill=WHITE, width=1)

    # one tick per birthday; born 14 days after perihelion
    cxm, cym = pos(math.pi)[0] / 2 + pos(0)[0] / 2, pos(math.pi)[1] / 2 + pos(0)[1] / 2
    fm = font(MONO, 10)
    t0 = 14 / 365.25
    for age in range(0, 75):
        E = kepler(2 * math.pi * (t0 + age) / PERIOD)
        x, y = pos(E)
        x2, y2 = pos(E + 1e-3)
        tx, ty = x2 - x, y2 - y
        n = math.hypot(tx, ty)
        nx, ny = -ty / n, tx / n
        if (x + nx - cxm) ** 2 + (y + ny - cym) ** 2 < (x - cxm) ** 2 + (y - cym) ** 2:
            nx, ny = -nx, -ny              # make the normal point outward
        if age == 0:
            continue
        ln = 9 if age % 10 == 0 else (5 if age % 5 == 0 else 3)
        d.line([(x, y), (x + nx * ln, y + ny * ln)], fill=WHITE)
        if age % 10 == 0:
            d.text((x + nx * 17, y + ny * 17), str(age), font=fm, fill=WHITE, anchor="mm")

    # Sun, and the one place where he came in and went out
    d.ellipse([sun[0] - 4, sun[1] - 4, sun[0] + 4, sun[1] + 4], fill=WHITE)
    px, py = pos(0)
    d.ellipse([px - 7, py - 2, px - 1, py + 4], fill=RED)
    d.rectangle([8, 254, 104, 292], fill=BLACK)
    d.line([(px - 5, py + 6), (px - 5, 258)], fill=RED)
    d.text((12, 262), "IN  30 NOV 1835", font=fm, fill=WHITE)
    d.text((12, 276), "OUT 21 APR 1910", font=fm, fill=WHITE)
    d.rectangle([8, 8, 196, 56], fill=BLACK)
    d.text((14, 12), "MARK TWAIN", font=font(SANSB, 14), fill=WHITE)
    d.text((14, 32), "ONE LAP OF HALLEY'S COMET,", font=fm, fill=WHITE)
    d.text((14, 44), "A TICK FOR EVERY BIRTHDAY", font=fm, fill=WHITE)
    save(img, 5)


if __name__ == "__main__":
    palace()
    rotonda()
    nilnil()
    sylacauga()
    one_lap()
    print("done")
