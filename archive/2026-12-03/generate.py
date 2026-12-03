#!/usr/bin/env python3
"""2026-12-03 — five pictures for a 400x300 black/white/red e-ink panel.

1. Neon        — Georges Claude lights the first neon tubes, Paris, 3 Dec 1910
2. Wallis      — John Wallis (b. 3 Dec 1616): the product that zigzags to pi/2
3. Turing sun  — Gray-Scott reaction-diffusion with a drifting parameter field
4. Proun 3.XII — hard-edged constructivist composition
5. Three corals— differential growth: three closed curves competing for the page

Needs: pillow, numpy, scipy.   Usage: python3 generate.py [outdir]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
from scipy.spatial import cKDTree

W, H = 400, 300
S = 3  # supersample
BLACK, WHITE, RED = (0, 0, 0), (255, 255, 255), (255, 0, 0)
PAL = np.array([BLACK, WHITE, RED], dtype=float)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261203)

F = "/usr/share/fonts/"
INTER = F + "opentype/inter/Inter-%s.otf"
DISPLAY = F + "opentype/inter/InterDisplay-%s.otf"
CALADEA = F + "truetype/crosextra/Caladea-%s.ttf"
MONO = F + "truetype/jetbrains-mono/JetBrainsMono-%s.ttf"
FREESERIF = F + "truetype/freefont/FreeSerif.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size))


def save(arr_idx, name):
    """arr_idx: HxW array of palette indices (0 black, 1 white, 2 red)."""
    im = Image.fromarray(arr_idx.astype(np.uint8), "P")
    im.putpalette([0, 0, 0, 255, 255, 255, 255, 0, 0] + [0] * (253 * 3))
    im.save(os.path.join(OUT, name), optimize=True)
    print("wrote", name)


def nearest(img):
    """Hard quantise an RGB image (any size) down to 400x300 palette indices."""
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    a = np.asarray(img.convert("RGB"), dtype=float)
    d = ((a[:, :, None, :] - PAL[None, None]) ** 2).sum(-1)
    return d.argmin(-1)


def dither(img):
    """Floyd-Steinberg (serpentine) into the 3-colour palette."""
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    a = np.asarray(img.convert("RGB"), dtype=float).copy()
    out = np.zeros((H, W), dtype=np.uint8)
    for y in range(H):
        xs = range(W) if y % 2 == 0 else range(W - 1, -1, -1)
        dx = 1 if y % 2 == 0 else -1
        for x in xs:
            p = a[y, x]
            i = int(((PAL - p) ** 2).sum(1).argmin())
            out[y, x] = i
            e = p - PAL[i]
            if 0 <= x + dx < W:
                a[y, x + dx] += e * 7 / 16
            if y + 1 < H:
                if 0 <= x - dx < W:
                    a[y + 1, x - dx] += e * 3 / 16
                a[y + 1, x] += e * 5 / 16
                if 0 <= x + dx < W:
                    a[y + 1, x + dx] += e * 1 / 16
    return out


# ---------------------------------------------------------------- 1. NEON
def neon():
    w, h = W * S, H * S

    def text_mask(txt, fnt, xy, stroke, anchor="mm"):
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).text(xy, txt, font=fnt, fill=255, anchor=anchor,
                               stroke_width=stroke, stroke_fill=255)
        return m

    big = font(DISPLAY % "Thin", 150 * S)
    cx, cy = w // 2, int(h * 0.43)
    tube = text_mask("néon", big, (cx, cy), 4 * S)
    core = text_mask("néon", big, (cx, cy), 1 * S)

    # a second, plain tube underlining the word: Claude's straight 12-metre tubes
    d = ImageDraw.Draw(tube)
    dc = ImageDraw.Draw(core)
    y0 = int(h * 0.735)
    x0, x1 = int(w * 0.11), int(w * 0.89)
    d.line([(x0, y0), (x1, y0)], fill=255, width=9 * S)
    for x in (x0, x1):
        d.ellipse([x - 4.5 * S, y0 - 4.5 * S, x + 4.5 * S, y0 + 4.5 * S], fill=255)
    dc.line([(x0, y0), (x1, y0)], fill=255, width=3 * S)

    t = np.asarray(tube, dtype=float) / 255
    glow = np.zeros_like(t)
    for r, k in ((6, 0.55), (16, 0.50), (40, 0.42), (90, 0.30)):
        glow += k * np.asarray(tube.filter(ImageFilter.GaussianBlur(r * S / 3 * 1.0)), dtype=float) / 255
    glow = np.clip(glow * 1.5, 0, 1) ** 1.05 * 0.95
    # faint reflection on the wall below, as if on a polished floor
    yy = np.linspace(0, 1, h)[:, None]
    glow *= 0.55 + 0.45 * (1 - np.clip((yy - 0.8) / 0.2, 0, 1))

    rgb = np.zeros((h, w, 3))
    rgb[..., 0] = 255 * np.maximum(glow, t)
    c = np.asarray(core.filter(ImageFilter.GaussianBlur(0.6 * S)), dtype=float) / 255
    rgb[..., 1] = 255 * c
    rgb[..., 2] = 255 * c
    img = Image.fromarray(rgb.astype(np.uint8), "RGB")

    idx = dither(img)
    # hard overlays at 1x: tube stays solid red, core solid white, crisp caption
    tube1 = np.asarray(tube.resize((W, H), Image.LANCZOS)) > 110
    core1 = np.asarray(core.resize((W, H), Image.LANCZOS)) > 120
    idx[tube1] = 2
    idx[core1] = 1

    cap = Image.new("L", (W, H), 0)
    dcap = ImageDraw.Draw(cap)
    fm = font(MONO % "Medium", 10)
    dcap.text((W // 2, 252), "GEORGES CLAUDE  ·  GRAND PALAIS, PARIS", font=fm, fill=255, anchor="mm")
    dcap.text((W // 2, 268), "3 · XII · 1910", font=font(MONO % "Bold", 11), fill=255, anchor="mm")
    # glass stand-offs holding the straight tube
    for x in (70, 150, 250, 330):
        dcap.line([(x, 226), (x, 232)], fill=255, width=1)
    c1 = np.asarray(cap) > 128
    # clear a dark halo so the caption stays legible inside the dithered glow
    halo = ndimage.binary_dilation(c1, iterations=2)
    idx[halo & ~tube1] = 0
    idx[c1] = 1
    save(idx, "1.png")


# ---------------------------------------------------------------- 2. WALLIS
def wallis():
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(img)

    # partial products after each single factor: 2/1, 2/3, 4/3, 4/5, 6/5, 6/7 ...
    n = 46
    facs, p, prods = [], 1.0, []
    for k in range(n):
        m = k // 2 + 1
        num, den = 2 * m, (2 * m - 1 if k % 2 == 0 else 2 * m + 1)
        facs.append((num, den))
        p *= num / den
        prods.append(p)
    target = math.pi / 2

    # plot area
    px0, px1 = 30 * S, 372 * S
    py_mid, amp = 185 * S, 215 * S  # px per unit

    def Y(v):
        return py_mid - (v - target) * amp

    xs = [px0 + (px1 - px0) * (k / (n - 1)) ** 0.82 for k in range(n)]
    # filled wedges between the zigzag and the limit: red above, black below
    for k in range(n - 1):
        a, b = prods[k], prods[k + 1]
        tcross = (target - a) / (b - a)
        xc = xs[k] + (xs[k + 1] - xs[k]) * tcross
        d.polygon([(xs[k], Y(a)), (xc, Y(target)), (xs[k], Y(target))],
                  fill=RED if a > target else BLACK)
        d.polygon([(xs[k + 1], Y(b)), (xc, Y(target)), (xs[k + 1], Y(target))],
                  fill=RED if b > target else BLACK)
    d.line([(px0 - 8 * S, Y(target)), (px1 + 14 * S, Y(target))], fill=BLACK, width=S)
    pts = [(xs[k], Y(prods[k])) for k in range(n)]
    d.line(pts, fill=BLACK, width=int(1.4 * S), joint="curve")
    for k in range(0, 9):
        x, y = pts[k]
        r = 2.6 * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE, outline=BLACK, width=S)

    # labels on the first factors
    fs = font(CALADEA % "Italic", 13 * S)
    for k in range(4):
        num, den = facs[k]
        x, y = pts[k]
        above = prods[k] > target
        yy = y - 17 * S if above else y + 17 * S
        if k == 0:
            yy = y + 2 * S
            x = x + 16 * S
        d.text((x, yy - 6 * S), str(num), font=fs, fill=BLACK, anchor="mm")
        d.line([(x - 5 * S, yy), (x + 5 * S, yy)], fill=BLACK, width=S)
        d.text((x, yy + 7 * S), str(den), font=fs, fill=BLACK, anchor="mm")

    # the limit, and the symbol he gave us
    d.text((px1 + 16 * S, Y(target) - 12 * S), "π/2", font=font(F + "truetype/freefont/FreeSerifItalic.ttf", 17 * S),
           fill=BLACK, anchor="rm")
    d.text((300 * S, 62 * S), "∞", font=font(FREESERIF, 150 * S), fill=BLACK, anchor="mm")
    d.text((22 * S, 16 * S), "John Wallis", font=font(CALADEA % "Bold", 21 * S), fill=BLACK)
    d.text((22 * S, 42 * S), "born 3 December 1616", font=font(CALADEA % "Italic", 13 * S), fill=BLACK)
    d.text((22 * S, 276 * S), "Arithmetica Infinitorum, 1656 — the product never arrives, only narrows.",
           font=font(CALADEA % "Italic", 11.5 * S), fill=BLACK)
    idx = nearest(img)
    save(idx, "2.png")


# ---------------------------------------------------------------- 3. TURING SUN
def turing():
    gw, gh = W, H
    U = np.ones((gh, gw))
    V = np.zeros((gh, gw))
    for _ in range(260):
        x, y = rng.integers(0, gw), rng.integers(0, gh)
        r = rng.integers(2, 5)
        V[max(0, y - r):y + r, max(0, x - r):x + r] = 0.5 + 0.2 * rng.random()
        U[max(0, y - r):y + r, max(0, x - r):x + r] = 0.25
    yy, xx = np.mgrid[0:gh, 0:gw]
    # parameters drift across the page: dots -> worms -> maze
    u = xx / gw
    v = yy / gh
    t = np.clip(0.75 * u + 0.35 * (1 - v) - 0.05, 0, 0.86)
    k = 0.0655 - 0.0065 * t
    f = 0.036 + 0.014 * t - 0.004 * np.sin(v * 5)
    Du, Dv = 0.16, 0.08

    def lap(A):
        return (np.roll(A, 1, 0) + np.roll(A, -1, 0) + np.roll(A, 1, 1) + np.roll(A, -1, 1)
                + 0.5 * (np.roll(np.roll(A, 1, 0), 1, 1) + np.roll(np.roll(A, 1, 0), -1, 1)
                         + np.roll(np.roll(A, -1, 0), 1, 1) + np.roll(np.roll(A, -1, 0), -1, 1))
                - 6 * A) / 3

    for _ in range(9000):
        uvv = U * V * V
        U += Du * lap(U) - uvv + f * (1 - U)
        V += Dv * lap(V) + uvv - (f + k) * V

    Vs = ndimage.zoom(V, 3, order=3)
    ink = Vs > 0.2
    lab, nlab = ndimage.label(ink)
    cy, cx, R = 0.40 * gh * 3, 0.64 * gw * 3, 62 * 3
    cents = ndimage.center_of_mass(ink, lab, range(1, nlab + 1))
    sizes = ndimage.sum(ink, lab, range(1, nlab + 1))
    is_red = np.zeros(nlab + 1, dtype=bool)
    for i, (c, s) in enumerate(zip(cents, sizes), start=1):
        if (c[0] - cy) ** 2 + (c[1] - cx) ** 2 < R * R and s < 0.08 * ink.size:
            is_red[i] = True
    redm = is_red[lab]
    # big connected mazes can't be coloured by component: clip those by the disc instead
    Y3, X3 = np.mgrid[0:gh * 3, 0:gw * 3]
    disc = (Y3 - cy) ** 2 + (X3 - cx) ** 2 < (R * 0.97) ** 2
    bigc = (sizes >= 0.08 * ink.size)
    big = np.concatenate([[False], bigc])[lab]
    redm |= big & disc
    rgb = np.full((gh * 3, gw * 3, 3), 255, dtype=np.uint8)
    rgb[ink] = BLACK
    rgb[redm] = RED
    idx = nearest(Image.fromarray(rgb, "RGB"))
    save(idx, "3.png")


# ---------------------------------------------------------------- 4. PROUN
def proun():
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(img)

    def P(pts):
        return [(x * S, y * S) for x, y in pts]

    def rot_rect(cx, cy, lw, lh, ang, fill, outline=None):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(cx + x * ca - y * sa, cy + x * sa + y * ca)
               for x, y in ((-lw / 2, -lh / 2), (lw / 2, -lh / 2), (lw / 2, lh / 2), (-lw / 2, lh / 2))]
        d.polygon(P(pts), fill=fill, outline=outline)

    # black field cut on the diagonal
    d.polygon(P([(0, 0), (150, 0), (62, 300), (0, 300)]), fill=BLACK)
    # hatched plane (a third tone made of lines)
    hatch = Image.new("L", (w, h), 0)
    dh = ImageDraw.Draw(hatch)
    dh.polygon(P([(190, 150), (400, 96), (400, 236), (236, 278)]), fill=255)
    lines = Image.new("L", (w, h), 0)
    dl = ImageDraw.Draw(lines)
    for i in range(-80, 200):
        x = i * 5 * S
        dl.line([(x, 0), (x + h, h)], fill=255, width=S)
    img.paste(BLACK, mask=Image.composite(lines, Image.new("L", (w, h), 0), hatch))
    d = ImageDraw.Draw(img)

    # white disc straddling the edge of the black field, ringed
    d.ellipse(P([(48, 96), (212, 260)]), fill=WHITE, outline=BLACK, width=2 * S)
    d.ellipse(P([(40, 88), (220, 268)]), outline=BLACK, width=S)
    d.arc(P([(18, 66), (242, 290)]), start=-62, end=38, fill=BLACK, width=S)
    d.arc(P([(18, 66), (242, 290)]), start=118, end=216, fill=WHITE, width=S)

    # the red wedge
    d.polygon(P([(388, 22), (360, 96), (128, 180)]), fill=RED)
    # black beams
    rot_rect(250, 214, 250, 13, -20, BLACK)
    rot_rect(292, 240, 120, 4, -20, BLACK)
    rot_rect(120, 60, 150, 5, 70, WHITE)
    rot_rect(302, 58, 9, 130, -20, BLACK)
    # small parts
    rot_rect(160, 268, 24, 24, -20, RED)
    rot_rect(322, 266, 15, 15, -20, WHITE, outline=BLACK)
    rot_rect(232, 46, 34, 9, 70, BLACK)
    d.ellipse(P([(120, 168), (136, 184)]), fill=BLACK)
    d.ellipse(P([(18, 20), (48, 50)]), fill=RED)
    d.line(P([(8, 284), (392, 148)]), fill=BLACK, width=S)
    d.line(P([(168, 10), (270, 290)]), fill=BLACK, width=S)
    # stepped ticks marching along the long thin line
    for i in range(9):
        t = 0.45 + i * 0.055
        x, y = 8 + 384 * t, 284 - 136 * t
        rot_rect(x + 2, y + 6, 2, 8 + i, -20, BLACK)

    # rotated type
    def rtext(txt, fnt, cx, cy, ang, fill):
        tmp = Image.new("L", (w, h), 0)
        ImageDraw.Draw(tmp).text((w // 2, h // 2), txt, font=fnt, fill=255, anchor="mm")
        tmp = tmp.rotate(ang, resample=Image.BICUBIC, center=(w // 2, h // 2),
                         translate=(cx * S - w // 2, cy * S - h // 2))
        img.paste(fill, mask=tmp)

    rtext("3.XII", font(INTER % "Black", 40 * S), 296, 160, 20, BLACK)
    rtext("ПРОУН", font(F + "truetype/dejavu/DejaVuSans-Bold.ttf", 15 * S), 35, 180, 73.6, WHITE)
    rtext("26", font(INTER % "Black", 30 * S), 128, 136, 20, RED)
    save(nearest(img), "4.png")


# ---------------------------------------------------------------- 5. CORALS
def corals():
    M = 7  # margin
    seeds = [((118, 190), 0), ((262, 96), 2), ((316, 228), 0), ((70, 62), 2)]
    loops = []
    for (cx, cy), col in seeds:
        n = 26
        a = np.linspace(0, 2 * np.pi, n, endpoint=False) + rng.random() * 6
        loops.append([np.c_[cx + 9 * np.cos(a), cy + 9 * np.sin(a)], col])

    R_REP, D_MAX, CAP = 5.6, 3.1, 13500
    it = 0
    while sum(len(l[0]) for l in loops) < CAP and it < 6000:
        it += 1
        allp = np.vstack([l[0] for l in loops])
        owner = np.concatenate([np.full(len(l[0]), i) for i, l in enumerate(loops)])
        tree = cKDTree(allp)
        pairs = tree.query_pairs(R_REP, output_type="ndarray")
        force = np.zeros_like(allp)
        if len(pairs):
            dvec = allp[pairs[:, 0]] - allp[pairs[:, 1]]
            dist = np.linalg.norm(dvec, axis=1) + 1e-9
            # other curves push harder: keeps a clear white channel between colonies
            other = owner[pairs[:, 0]] != owner[pairs[:, 1]]
            mag = (1 - dist / R_REP) * np.where(other, 1.6, 1.0)
            fv = dvec / dist[:, None] * mag[:, None]
            np.add.at(force, pairs[:, 0], fv)
            np.add.at(force, pairs[:, 1], -fv)
        off = 0
        for l in loops:
            p = l[0]
            n = len(p)
            mid = (np.roll(p, 1, 0) + np.roll(p, -1, 0)) / 2
            step = 0.55 * force[off:off + n] + 0.42 * (mid - p) + rng.normal(0, 0.03, p.shape)
            mag = np.linalg.norm(step, axis=1, keepdims=True)
            step *= np.minimum(1, 0.7 / (mag + 1e-9))
            p = p + step
            p[:, 0] = np.clip(p[:, 0], M, W - M)
            p[:, 1] = np.clip(p[:, 1], M, H - M)
            off += n
            # split long edges, plus a little random growth
            nxt = np.roll(p, -1, 0)
            elen = np.linalg.norm(nxt - p, axis=1)
            split = elen > D_MAX
            if it % 4 == 0:
                split |= (rng.random(n) < 0.012) & (elen > 1.3)
            if split.any():
                out = np.empty((n + split.sum(), 2))
                pos = np.arange(n) + np.concatenate([[0], np.cumsum(split)[:-1]])
                out[pos] = p
                out[pos[split] + 1] = (p[split] + nxt[split]) / 2
                p = out
            l[0] = p
    print("corals: iterations", it, "nodes", [len(l[0]) for l in loops])

    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), WHITE)
    d = ImageDraw.Draw(img)
    for p, col in loops:
        pts = [(x * S, y * S) for x, y in p]
        d.polygon(pts, fill=(BLACK, WHITE, RED)[col])
        d.line(pts + pts[:1], fill=(BLACK, WHITE, RED)[col], width=int(1.2 * S), joint="curve")
    save(nearest(img), "5.png")


if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "12345"
    for ch, fn in zip("12345", (neon, wallis, turing, proun, corals)):
        if ch in which:
            fn()
