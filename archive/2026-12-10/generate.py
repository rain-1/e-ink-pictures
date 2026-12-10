#!/usr/bin/env python3
"""2026-12-10 — five pictures for a 400x300 black/white/red e-ink panel.

Everything here is drawn 1:1 in pure palette colours: no antialiasing, no
error-diffusion. Greys, where wanted, are made on purpose out of hatching,
stipple or grain.

  1  Note G          Lovelace's Bernoulli program as a laced chain of punch cards
  2  Slant of light  Dickinson, Fr320 — text inverted where the light falls
  3  Chladni 12/10   sand on a vibrating square plate, mode (12,10)
  4  Proun 344       a constructivist composition for day 344 of the year
  5  Identity        the identity element of the sandpile group of this screen
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 400, 300
K, WH, R = 0, 1, 2  # palette indices
PALETTE = [0, 0, 0, 255, 255, 255, 255, 0, 0]

F = "/usr/share/fonts/"
INTER = F + "opentype/inter/Inter-%s.otf"
MONO = F + "truetype/jetbrains-mono/JetBrainsMono-%s.ttf"
SERIF = F + "truetype/freefont/FreeSerif%s.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def canvas(bg=WH):
    im = Image.new("P", (W, H), bg)
    im.putpalette(PALETTE)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"  # hard-edged glyphs
    return im, d


def save(arr_or_im, path):
    if isinstance(arr_or_im, np.ndarray):
        im = Image.fromarray(arr_or_im.astype(np.uint8), "P")
        im.putpalette(PALETTE)
    else:
        im = arr_or_im
    assert im.size == (W, H)
    assert set(np.unique(np.asarray(im))) <= {0, 1, 2}
    im.save(path, optimize=True)


# ---------------------------------------------------------------- 1. Note G
# The 25 operations of the table in Note G (1843). (op, reads, writes)
NOTE_G = [
    ("x", (2, 3), (4, 5, 6)),
    ("-", (4, 1), (4,)),
    ("+", (5, 1), (5,)),
    ("/", (5, 4), (11,)),  # printed this way round: the famous first bug
    ("/", (11, 2), (11,)),
    ("-", (13, 11), (13,)),
    ("-", (3, 1), (10,)),
    ("+", (2, 7), (7,)),
    ("/", (6, 7), (11,)),
    ("x", (21, 11), (12,)),
    ("+", (12, 13), (13,)),
    ("-", (10, 1), (10,)),
    ("-", (6, 1), (6,)),
    ("+", (1, 7), (7,)),
    ("/", (6, 7), (8,)),
    ("x", (8, 11), (11,)),
    ("-", (6, 1), (6,)),
    ("+", (1, 7), (7,)),
    ("/", (6, 7), (9,)),
    ("x", (9, 11), (11,)),
    ("x", (22, 11), (12,)),
    ("+", (12, 13), (13,)),
    ("-", (10, 1), (10,)),
    ("+", (13, 24), (24,)),
    ("+", (1, 3), (3,)),
]


def note_g(path):
    im, d = canvas(K)
    f_t = font(INTER % "Black", 21)
    f_s = font(INTER % "SemiBold", 10)
    f_x = font(INTER % "SemiBold", 9)

    d.text((14, 6), "NOTE G", font=f_t, fill=WH)
    d.text((386, 7), "A. A. L.   10 XII 1815", font=f_s, fill=WH, anchor="ra")
    d.text((386, 19), "Bernoulli numbers, 1843", font=f_s, fill=R, anchor="ra")

    top, pitch, ch = 46, 9, 7
    x0, x1 = 30, 372
    ops = "x-/+"
    opx = [x0 + 8 + i * 10 for i in range(4)]
    vx0 = x0 + 56
    vpitch = 11
    varx = [vx0 + (v - 1) * vpitch + (4 if v > 10 else 0) + (4 if v > 20 else 0)
            for v in range(1, 25)]

    # column heads
    for i, o in enumerate("×−÷+"):
        d.text((opx[i] + 2, top - 6), o, font=f_x, fill=WH, anchor="mm")
    for v in (1, 5, 10, 13, 20, 24):
        d.text((varx[v - 1] + 3, top - 6), "V%d" % v, font=f_x, fill=WH, anchor="mm")

    # lacing cords, behind the cards
    cords = (x0 + 3, x0 + 49, x1 - 4)
    bottom = top + 25 * pitch
    for cx in cords:
        d.line((cx, top - 2, cx, bottom + 1), fill=R, width=2)

    for i, (op, reads, writes) in enumerate(NOTE_G):
        y = top + i * pitch
        d.rectangle((x0, y, x1, y + ch - 1), fill=WH)
        # the cord dips through a lacing hole on every card
        for cx in cords:
            d.rectangle((cx, y + 2, cx + 1, y + 4), fill=R)
            d.point((cx, y), fill=WH), d.point((cx + 1, y), fill=WH)
        ox = opx[ops.index(op)]
        d.rectangle((ox, y + 1, ox + 4, y + 5), fill=K)
        for v in reads:
            vx = varx[v - 1]
            d.rectangle((vx + 1, y + 1, vx + 5, y + 5), fill=K)
        for v in writes:
            vx = varx[v - 1]
            d.rectangle((vx + 1, y + 1, vx + 5, y + 5), fill=R)
            if v in reads:  # read and overwritten: red hole, black core
                d.rectangle((vx + 2, y + 2, vx + 4, y + 4), fill=K)
        if (i + 1) % 5 == 0 or i == 0:
            d.text((x0 - 5, y + 3), "%d" % (i + 1), font=f_x, fill=WH, anchor="rm")

    # the loop: operations 13–23 are repeated
    ya, yb = top + 12 * pitch, top + 23 * pitch - 3
    bx = x1 + 8
    d.line((bx - 3, ya, bx, ya, bx, yb, bx - 3, yb), fill=R)
    d.polygon((bx - 3, ya - 3, bx - 3, ya + 3, bx - 7, ya), fill=R)
    for j, c in enumerate("LOOP"):
        d.text((bx + 8, (ya + yb) // 2 - 15 + j * 10), c, font=f_x, fill=R, anchor="mm")

    d.text((200, 286), "“weaves algebraical patterns just as the Jacquard-loom",
           font=f_x, fill=WH, anchor="mm")
    d.text((200, 295), "weaves flowers and leaves”", font=f_x, fill=WH, anchor="mm")
    save(im, path)


# ------------------------------------------------------- 2. Slant of light
def slant(path):
    lines = [
        ("There’s a certain Slant of light,", False),
        ("Winter Afternoons", True),
        ("That oppresses, like the Heft", False),
        ("Of Cathedral Tunes", True),
    ]
    f = font(SERIF % "BoldItalic", 25)
    f_s = font(INTER % "SemiBold", 9)

    text = Image.new("1", (W, H), 0)
    dt = ImageDraw.Draw(text)
    dt.fontmode = "1"
    dashes = []
    x, y0, lead = 26, 62, 46
    for i, (s, dash) in enumerate(lines):
        y = y0 + i * lead
        xi = x + (24 if i % 2 else 0)
        dt.text((xi, y), s, font=f, fill=1, anchor="ls")
        if dash:
            wd = dt.textlength(s, font=f)
            dashes.append((int(xi + wd + 9), y - 8))
    dt.text((374, 284), "EMILY DICKINSON  ·  B. 10 DEC 1830  ·  FR 320",
            font=f_s, fill=1, anchor="rs")
    T = np.asarray(text).astype(bool)

    # light through a three-paned window, falling at a winter-afternoon angle
    yy, xx = np.mgrid[0:H, 0:W]
    u = xx + yy * 1.15  # shear: beams lean
    L = np.zeros((H, W), bool)
    for a, b in ((236, 318), (323, 405), (410, 492)):
        L |= (u >= a) & (u < b)
    L &= (yy > 14) & (yy < 268)

    out = np.where(L ^ T, WH, K).astype(np.uint8)
    # floor line of dust motes in the beams: sparse stipple at their feet
    rng = np.random.default_rng(1830)
    motes = (rng.random((H, W)) < 0.035) & ~L & (u >= 236) & (u < 492) & (yy >= 268) & (yy < 276)
    out[motes] = WH

    im = Image.fromarray(out, "P")
    im.putpalette(PALETTE)
    d = ImageDraw.Draw(im)
    for dx, dy in dashes:  # her dashes, the only red
        d.rectangle((dx, dy, dx + 26, dy + 2), fill=R)
    save(im, path)


# ------------------------------------------------------------- 3. Chladni
def chladni(path):
    rng = np.random.default_rng(1210)
    S, ox, oy = 276, 12, 12
    m, n = 12, 10
    out = np.zeros((H, W), np.uint8)

    N = 900000
    x = rng.random(N)
    y = rng.random(N)
    u = (np.cos(m * np.pi * x) * np.cos(n * np.pi * y)
         - np.cos(n * np.pi * x) * np.cos(m * np.pi * y))
    keep = rng.random(N) < np.exp(-(u / 0.11) ** 2) * 0.16
    px = (ox + x[keep] * S).astype(int)
    py = (oy + y[keep] * S).astype(int)
    # grain colour remembers which way the plate was moving beside it
    col = np.where(u[keep] > 0, R, WH)
    out[py, px] = col

    im = Image.fromarray(out, "P")
    im.putpalette(PALETTE)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    # plate corners
    for cx, cy, sx, sy in ((ox - 4, oy - 4, 1, 1), (ox + S + 3, oy - 4, -1, 1),
                           (ox - 4, oy + S + 3, 1, -1), (ox + S + 3, oy + S + 3, -1, -1)):
        d.line((cx, cy, cx + 7 * sx, cy), fill=WH)
        d.line((cx, cy, cx, cy + 7 * sy), fill=WH)

    f_b = font(INTER % "Black", 30)
    f_s = font(INTER % "SemiBold", 10)
    f_x = font(INTER % "SemiBold", 9)
    tx = 304
    d.text((tx, 10), "12", font=f_b, fill=WH)
    d.line((tx, 48, tx + 84, 48), fill=R, width=2)
    d.text((tx, 52), "10", font=f_b, fill=R)
    for i, s in enumerate(("KLANGFIGUR", "square plate", "m = 12", "n = 10")):
        d.text((tx, 100 + i * 12), s, font=f_s, fill=WH)
    for i, s in enumerate(("cos mπx cos nπy", "− cos nπx cos mπy", "= 0")):
        d.text((tx, 162 + i * 11), s, font=f_x, fill=WH)
    for i, s in enumerate(("sand gathers", "where nothing", "moves.")):
        d.text((tx, 216 + i * 11), s, font=f_x, fill=WH)
    d.text((tx, 280), "E.F.F. CHLADNI 1787", font=f_x, fill=R)
    save(im, path)


# --------------------------------------------------------------- 4. Proun
def hatch_mask(kind, period=4):
    yy, xx = np.mgrid[0:H, 0:W]
    if kind == "/":
        return (xx + yy) % period == 0
    if kind == "\\":
        return (xx - yy) % period == 0
    if kind == "-":
        return yy % period == 0
    if kind == "|":
        return xx % period == 0
    if kind == ".":
        return (xx % period == 0) & (yy % period == 0)
    raise ValueError(kind)


def poly_mask(pts):
    m = Image.new("1", (W, H), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1)
    return np.asarray(m).astype(bool)


def proun(path):
    out = np.full((H, W), WH, np.uint8)

    def fill(pts, colour, hatch=None, period=4, outline=True):
        m = poly_mask(pts)
        if hatch is None:
            out[m] = colour
        else:
            out[m] = WH
            out[m & hatch_mask(hatch, period)] = colour
        if outline:
            e = Image.new("1", (W, H), 0)
            ImageDraw.Draw(e).polygon([tuple(p) for p in pts], outline=1)
            out[np.asarray(e).astype(bool)] = K

    # axonometric basis: x to lower-right, y to upper-right, z up
    def ax(o, a, b, c):
        ex = np.array([0.94, 0.34]); ey = np.array([0.80, -0.60]); ez = np.array([0.0, -1.0])
        return np.array(o, float) + a * ex + b * ey + c * ez

    def box(o, sx, sy, sz, top, left, right):
        P = lambda a, b, c: ax(o, a, b, c)
        fill([P(0, 0, 0), P(sx, 0, 0), P(sx, 0, sz), P(0, 0, sz)], *left)    # front (x–z)
        fill([P(sx, 0, 0), P(sx, sy, 0), P(sx, sy, sz), P(sx, 0, sz)], *right)  # side (y–z)
        fill([P(0, 0, sz), P(sx, 0, sz), P(sx, sy, sz), P(0, sy, sz)], *top)   # top

    # ground: a great tilted black plane, and a circle it cuts
    yy, xx = np.mgrid[0:H, 0:W]
    disc = (xx - 148) ** 2 + (yy - 150) ** 2 <= 112 ** 2
    out[disc & hatch_mask(".", 3)] = K
    ring = np.abs(np.hypot(xx - 148, yy - 150) - 112) < 0.8
    out[ring] = K

    fill([(40, 262), (330, 20), (352, 46), (62, 288)], K)             # the long black beam
    fill([(232, 215), (398, 276), (392, 292), (226, 231)], R, outline=False)  # red bar
    # the red wedge, driving into the circle
    fill([(4, 40), (190, 128), (38, 150)], R, outline=False)

    # floating slabs and blocks
    box((150, 150), 86, 30, 10, (WH,), (K, "|", 3), (K,))
    box((196, 118), 34, 34, 56, (WH,), (K, "-", 3), (R,))
    box((262, 208), 60, 16, 22, (K, "/", 4), (WH,), (K, "\\", 3))
    box((92, 232), 26, 60, 6, (R,), (K,), (K,))

    # thin instruments: axis lines, a quarter arc, ticks
    im = Image.fromarray(out, "P")
    im.putpalette(PALETTE)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    d.line((10, 290, 300, 6), fill=K)
    d.line((120, 12, 392, 190), fill=K)
    d.arc((250, 20, 380, 150), 200, 320, fill=K)
    d.arc((256, 26, 374, 144), 200, 320, fill=R)
    for i in range(9):
        t = i / 8
        x = 120 + t * 272; y = 12 + t * 178
        d.line((x, y, x + 5, y - 8), fill=K)
    d.ellipse((330, 60, 352, 82), fill=R)
    d.ellipse((364, 214, 372, 222), fill=K)
    d.rectangle((14, 196, 44, 226), fill=K)          # small black square
    d.rectangle((20, 202, 38, 220), fill=WH)

    f_b = font(INTER % "Black", 17)
    f_x = font(INTER % "SemiBold", 9)
    d.text((12, 8), "PROUN 344", font=f_b, fill=K)
    d.text((13, 30), "10 · XII · 2026", font=f_x, fill=K)
    save(im, path)


# ------------------------------------------------------- 5. Sandpile identity
def stabilize(a):
    a = a.copy()
    while True:
        t = a >> 2
        if not t.any():
            return a
        a &= 3
        a[1:, :] += t[:-1, :]
        a[:-1, :] += t[1:, :]
        a[:, 1:] += t[:, :-1]
        a[:, :-1] += t[:, 1:]


def sandpile(path, cache):
    if os.path.exists(cache):
        ident = np.load(cache)
    else:
        six = np.full((H, W), 6, np.int64)
        ident = stabilize(six - stabilize(six))  # (2·max − (2·max)°)°: ≡ 0 and recurrent
        # check: adding the identity to a recurrent state leaves it unchanged
        three = np.full((H, W), 3, np.int64)
        assert (stabilize(three + ident) == three).all()
        np.save(cache, ident)
    # 3 grains (the commonest height) is paper; 0 and 2 are ink; the rare 1s are red
    out = np.array([K, R, K, WH], np.uint8)[ident]
    save(out, path)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    only = sys.argv[1:]
    jobs = {
        "1": lambda p: note_g(p),
        "2": lambda p: slant(p),
        "3": lambda p: chladni(p),
        "4": lambda p: proun(p),
        "5": lambda p: sandpile(p, os.path.join(os.environ.get("TMPDIR", "/tmp"), "sandpile_id_400x300.npy")),
    }
    for k, fn in jobs.items():
        if not only or k in only:
            fn(os.path.join(here, k + ".png"))
            print("wrote", k)
