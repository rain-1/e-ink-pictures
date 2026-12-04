#!/usr/bin/env python3
"""2026-12-04 — five pictures for a 400x300 black/white/red e-ink panel.

House rules for this set: no dithering anywhere. Tone comes from stipple,
engraved line weight, or grids; edges are hard; red appears once per picture
and means something.

Run:  python3 generate.py [outdir]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 400, 300
K, WH, R = (0, 0, 0), (255, 255, 255), (255, 0, 0)
PAL = np.array([K, WH, R], dtype=np.int32)

INTER = "/usr/share/fonts/opentype/inter/"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
SERIF_I = "/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def snap(img):
    """Force every pixel to the nearest of the three inks; return mode-P image."""
    a = np.asarray(img.convert("RGB"), dtype=np.int32)
    d = ((a[:, :, None, :] - PAL[None, None, :, :]) ** 2).sum(-1)
    idx = d.argmin(-1).astype(np.uint8)
    out = Image.fromarray(idx, mode="P")
    out.putpalette([0, 0, 0, 255, 255, 255, 255, 0, 0] + [0, 0, 0] * 253)
    return out


def down(img, s):
    """Supersampled canvas -> panel size, hard-thresholded (no greys)."""
    return snap(img.resize((W, H), Image.BOX))


def seal(d, x=W - 13, y=H - 13, ink=R, dot=WH):
    """The mark: a 7px square with a hole. Goes on everything."""
    d.rectangle([x, y, x + 6, y + 6], fill=ink)
    d.rectangle([x + 2, y + 2, x + 4, y + 4], fill=dot)


# ---------------------------------------------------------------- 1. Barbarazweig
def barbarazweig():
    S = 4
    rng = random.Random(1204)
    img = Image.new("RGB", (W * S, H * S), WH)
    d = ImageDraw.Draw(img)
    buds = []

    def twig(x, y, ang, length, width, depth):
        n = max(3, int(length / 9))
        for i in range(n):
            ang += rng.uniform(-0.16, 0.16)
            if i % 3 == 2:                       # cherry wood kinks at each node
                ang += rng.choice([-1, 1]) * rng.uniform(0.12, 0.3)
            nx = x + math.cos(ang) * length / n
            ny = y - math.sin(ang) * length / n
            w = max(1.5, width * (1 - 0.55 * i / n))
            d.line([x * S, y * S, nx * S, ny * S], fill=K, width=int(w * S))
            d.ellipse([(nx - w / 2) * S, (ny - w / 2) * S,
                       (nx + w / 2) * S, (ny + w / 2) * S], fill=K)
            x, y = nx, ny
            if depth < 2 and i > 1 and rng.random() < (0.16 if depth else 0.3):
                side = rng.choice([-1, 1])
                twig(x, y, ang + side * rng.uniform(0.45, 0.95),
                     length * rng.uniform(0.3, 0.5), w * 0.62, depth + 1)
            elif rng.random() < 0.3:             # a spur with a bud cluster
                side = rng.choice([-1, 1])
                sa = ang + side * rng.uniform(0.8, 1.4)
                sl = rng.uniform(4, 8)
                bx, by = x + math.cos(sa) * sl, y - math.sin(sa) * sl
                d.line([x * S, y * S, bx * S, by * S], fill=K, width=int(1.5 * S))
                buds.append((bx, by, sa))
        buds.append((x, y, ang))

    # the cut branch, standing in its jar
    twig(118, 232, 1.2, 205, 4.6, 0)
    twig(120, 232, 1.75, 110, 2.8, 1)

    for bx, by, a in buds:
        r = rng.uniform(2.2, 3.3)
        ex, ey = bx + math.cos(a) * r, by - math.sin(a) * r
        d.ellipse([(ex - r) * S, (ey - r) * S, (ex + r) * S, (ey + r) * S], fill=R)

    # jar: outline only, water drawn as a few level lines
    jx0, jx1, jy0, jy1 = 96, 144, 224, 284
    d.rectangle([jx0 * S, jy0 * S, jx1 * S, jy1 * S], fill=WH, outline=K, width=2 * S)
    d.rectangle([(jx0 - 3) * S, (jy0 - 4) * S, (jx1 + 3) * S, jy0 * S], fill=K)
    d.line([118 * S, 222 * S, 113 * S, 276 * S], fill=K, width=5 * S)   # stem in water
    for i, yy in enumerate(range(244, 282, 6)):
        seg = 46 - 2 * 2
        off = (i % 2) * 7
        for xx in range(jx0 + 4 + off, jx1 - 6, 14):
            d.line([xx * S, yy * S, min(xx + 8, jx1 - 4) * S, yy * S], fill=K, width=S)
    d.line([0, 285 * S, W * S, 285 * S], fill=K, width=S)               # the sill

    img = down(img, S).convert("RGB")
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    # twenty days to wait: today's tick is red, Christmas Eve is the tall one
    x0 = 190
    for i in range(21):
        x = x0 + i * 9
        tall = 12 if i == 20 else 6
        d.line([x, 274 - tall, x, 274], fill=R if i == 0 else K, width=1 if i else 2)
    d.text((x0 - 1, 244), "4 · XII", font=font(INTER + "Inter-Bold.otf", 11), fill=K)
    d.text((x0 + 180, 240), "24", font=font(INTER + "Inter-Bold.otf", 11), fill=K, anchor="ma")
    d.text((398, 6), "Barbarazweig", font=font(SERIF_I, 19), fill=K, anchor="ra")
    d.text((398, 29), "cut today, in flower by Christmas",
           font=font(INTER + "Inter-Medium.otf", 10), fill=K, anchor="ra")
    seal(d, ink=K)
    return snap(img)


# ---------------------------------------------------------------- 2. Chladni
def chladni():
    rng = np.random.default_rng(1787)            # year of Chladni's "Entdeckungen"
    img = Image.new("RGB", (W, H), WH)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    px = img.load()
    P, GX, X0, Y0, ROW = 84, 12, 14, 9, 96
    modes = [(1, 2, +1), (1, 3, -1), (2, 3, +1), (1, 4, +1),
             (2, 4, -1), (3, 4, +1), (1, 5, -1), (2, 5, +1),
             (3, 5, -1), (4, 5, +1), (2, 6, -1), (3, 7, +1)]
    red_plate = 6
    f6 = font(MONO, 8)
    for i, (n, m, sgn) in enumerate(modes):
        cx, cy = X0 + (i % 4) * (P + GX), Y0 + (i // 4) * ROW
        plate = R if i == red_plate else K
        d.rectangle([cx, cy, cx + P - 1, cy + P - 1], fill=plate)
        # throw sand; a grain stays only where the plate is nearly still
        pts = rng.random((26000, 2))
        x, y = pts[:, 0], pts[:, 1]
        f = (np.cos(n * np.pi * x) * np.cos(m * np.pi * y)
             + sgn * np.cos(m * np.pi * x) * np.cos(n * np.pi * y))
        keep = rng.random(len(f)) < np.exp(-(np.abs(f) / 0.085) ** 2)
        for u, v in pts[keep]:
            px[cx + int(u * P), cy + int(v * P)] = WH
        d.text((cx, cy + P + 1), f"{n}·{m}{'+' if sgn > 0 else '−'}", font=f6, fill=K)
    seal(d, ink=K)
    return snap(img)


# ---------------------------------------------------------------- 3. Weave draft
def draft():
    img = Image.new("RGB", (W, H), WH)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    C = 6                                        # cell pitch; 5px ink + 1px gap
    NW, NP, SH = 54, 40, 4
    X0, Y0 = 22, 15
    # threading: a point twill that keeps changing its mind
    seq, s, step = [], 0, 1
    runs = [4, 3, 6, 2, 5, 4, 3, 6, 2, 5, 4, 3, 7]
    for r in runs:
        for _ in range(r):
            seq.append(s % SH)
            s += step
        step = -step
        s += 2 * step
    threading = seq[:NW]
    tieup = [[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 1, 1], [1, 0, 0, 1]]  # 2/2 twill
    tr, t, step = [], 0, 1
    for r in [5, 4, 7, 3, 6, 5, 4, 6]:
        for _ in range(r):
            tr.append(t % 4)
            t += step
        step = -step
        t += 2 * step
    treadling = tr[:NP]
    redwarp = {j for j in range(NW) if j % 9 in (4,)}

    def cell(cx, cy, col):
        d.rectangle([cx, cy, cx + C - 2, cy + C - 2], fill=col)

    ty = Y0
    for j, sh in enumerate(threading):
        cell(X0 + j * C, ty + (SH - 1 - sh) * C, R if j in redwarp else K)
    dy = Y0 + SH * C + C
    tx = X0 + NW * C + C
    for a in range(4):
        for b in range(SH):
            if tieup[a][b]:
                cell(tx + a * C, ty + (SH - 1 - b) * C, K)
    for i, t_ in enumerate(treadling):
        cell(tx + t_ * C, dy + i * C, K)
    for i, t_ in enumerate(treadling):
        for j, sh in enumerate(threading):
            if tieup[t_][sh]:                    # warp is up: we see the warp
                cell(X0 + j * C, dy + i * C, R if j in redwarp else K)
    # thin frame lines, the way a draft is ruled
    for (a, b, c, e) in [(X0 - 3, ty - 3, X0 + NW * C + 1, ty + SH * C + 1),
                         (tx - 3, ty - 3, tx + 4 * C + 1, ty + SH * C + 1),
                         (tx - 3, dy - 3, tx + 4 * C + 1, dy + NP * C + 1),
                         (X0 - 3, dy - 3, X0 + NW * C + 1, dy + NP * C + 1)]:
        d.rectangle([a, b, c, e], outline=K)
    lab = Image.new("RGB", (240, 12), WH)
    ld = ImageDraw.Draw(lab)
    ld.fontmode = "1"
    ld.text((0, 0), "draft 1204 · 4 shafts · 2/2 twill · every ninth end red",
                             font=font(MONO, 8), fill=K)
    img.paste(lab.rotate(90, expand=True), (tx + 4 * C + 6, dy + NP * C - 240 + 1))
    seal(d, x=W - 13, y=6, ink=K)
    return snap(img)


# ---------------------------------------------------------------- 4. Old moon, Venus, Spica
def dawn():
    S = 4
    img = Image.new("RGB", (W * S, H * S), WH)
    d = ImageDraw.Draw(img)
    venus, moon, spica = (232, 78), (196, 186), (318, 30)
    MR = 25
    # sky as an engraving: one line every 5px, fat at the top, hair-thin at dawn.
    # Inside the moon's disc the lines thin out -> earthshine.
    for y in range(0, 262, 5):
        t = y / 262
        th = 4.3 * (1 - t) ** 0.62 + 0.5
        d.rectangle([0, int((y + 2.5 - th / 2) * S), W * S, int((y + 2.5 + th / 2) * S)], fill=K)
    d.ellipse([(moon[0] - MR) * S, (moon[1] - MR) * S,
               (moon[0] + MR) * S, (moon[1] + MR) * S], fill=WH)
    for y in range(0, 262, 5):
        if abs(y + 2.5 - moon[1]) < MR:
            half = math.sqrt(MR ** 2 - (y + 2.5 - moon[1]) ** 2)
            d.rectangle([int((moon[0] - half) * S), int((y + 2.5 - 0.4) * S),
                         int((moon[0] + half) * S), int((y + 2.5 + 0.4) * S)], fill=K)
    # sunlit sliver (11%), horns tilted toward the unrisen sun at lower left
    lit = Image.new("L", (W * S, H * S), 0)
    ld = ImageDraw.Draw(lit)
    ld.ellipse([(moon[0] - MR) * S, (moon[1] - MR) * S,
                (moon[0] + MR) * S, (moon[1] + MR) * S], fill=255)
    ox, oy = 6.0, -6.4
    ld.ellipse([(moon[0] - MR + ox) * S, (moon[1] - MR + oy) * S,
                (moon[0] + MR + ox) * S, (moon[1] + MR + oy) * S], fill=0)
    img.paste(WH, (0, 0), lit)
    # Venus: a clearing in the lines, then the only red on the page
    vx, vy = venus
    d.ellipse([(vx - 11) * S, (vy - 11) * S, (vx + 11) * S, (vy + 11) * S], fill=WH)
    for a in range(8):
        ang = a * math.pi / 4
        L = 17 if a % 2 == 0 else 9
        d.line([vx * S, vy * S, (vx + math.cos(ang) * L) * S, (vy + math.sin(ang) * L) * S],
               fill=WH, width=S)
    d.ellipse([(vx - 5) * S, (vy - 5) * S, (vx + 5) * S, (vy + 5) * S], fill=R)
    sx, sy = spica
    d.ellipse([(sx - 2.6) * S, (sy - 2.6) * S, (sx + 2.6) * S, (sy + 2.6) * S], fill=WH)
    # rooftops
    rng = random.Random(5)
    x = 0
    pts = [(0, H)]
    while x < W:
        h = rng.choice([262, 256, 268, 250, 272])
        w = rng.choice([22, 34, 46, 18])
        if rng.random() < 0.4:                   # a gable
            pts += [(x, h + 8), (x + w / 2, h - 8), (x + w, h + 8)]
        else:
            pts += [(x, h), (x + w, h)]
            if rng.random() < 0.5:               # chimney
                c = x + w * 0.6
                pts[-1:-1] = [(c, h), (c, h - 9), (c + 5, h - 9), (c + 5, h)]
        x += w
    pts.append((W, H))
    d.polygon([(p[0] * S, p[1] * S) for p in pts], fill=K)
    img = down(img, S).convert("RGB")
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    f = font(INTER + "Inter-Medium.otf", 9)
    d.text((6, 286), "5 XII, an hour before sunrise, south-east — the old moon, Venus, Spica",
           font=f, fill=WH)
    seal(d, ink=WH, dot=K)
    return snap(img)


# ---------------------------------------------------------------- 5. Rilke
def rilke():
    img = Image.new("RGB", (W, H), R)
    d = ImageDraw.Draw(img)
    blk = INTER + "InterDisplay-Black.otf"

    def fit(text, width, path=blk):
        size = 10
        while font(path, size + 1).getlength(text) <= width:
            size += 1
        return font(path, size)

    M = 14
    d.text((M, 14), "Laß dir Alles geschehn:", font=font(INTER + "Inter-Bold.otf", 19), fill=K)
    f1 = fit("Schönheit", W - 2 * M)
    b1 = f1.getbbox("Schönheit")
    y = 48
    d.text((M - b1[0], y - b1[1]), "Schönheit", font=f1, fill=WH)
    y += b1[3] - b1[1] + 12
    f2 = fit("und Schrecken.", W - 2 * M)
    b2 = f2.getbbox("und Schrecken.")
    d.text((M - b2[0], y - b2[1]), "und Schrecken.", font=f2, fill=K)
    y += b2[3] - b2[1] + 18
    d.rectangle([M, y, W - M, y + 2], fill=WH)
    y += 16
    f3 = fit("Man muß nur gehn:", 290, INTER + "Inter-Black.otf")
    d.text((M, y), "Man muß nur gehn:", font=f3, fill=WH)
    y += f3.size + 6
    d.text((M, y), "Kein Gefühl ist das fernste.", font=font(INTER + "Inter-Bold.otf", 21), fill=K)
    d.text((M, H - 19), "Rainer Maria Rilke  ·  * 4. Dezember 1875  ·  Das Stunden-Buch",
           font=font(INTER + "Inter-Medium.otf", 10), fill=WH)
    seal(d, ink=WH, dot=R)
    return snap(img)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out, exist_ok=True)
    for i, fn in enumerate([barbarazweig, chladni, draft, dawn, rilke], 1):
        im = fn()
        assert im.size == (W, H)
        im.save(os.path.join(out, f"{i}.png"), optimize=True)
        print(i, fn.__name__, sorted(set(im.tobytes())))
