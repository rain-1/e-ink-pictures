#!/usr/bin/env python3
"""2026-12-09 -- five pictures for a 400x300 black/white/red e-ink panel.
1 nanosecond  2 the demo  3 sandpile identity  4 asanoha  5 apricity
Run from anywhere: writes 1..5.png next to this file and into ../../images/.
"""
import math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 400, 300
K, WHT, RED = (0, 0, 0), (255, 255, 255), (255, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
F = "/usr/share/fonts/truetype/dejavu/"
JP = "/usr/share/fonts/truetype/fonts-japanese-gothic.ttf"
ALT = {"DejaVuSerif-Italic": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"}
def font(name, size): return ImageFont.truetype(ALT.get(name, F + name + ".ttf"), size)

def snap(img):
    """Force every pixel to the nearest of the three inks, save-ready mode P."""
    a = np.asarray(img.convert("RGB")).astype(int)
    pal = np.array([K, WHT, RED])
    idx = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1).astype(np.uint8)
    out = Image.fromarray(idx, "P")
    out.putpalette([0, 0, 0, 255, 255, 255, 255, 0, 0] + [0] * 759)
    return out

def save(img, n):
    p = os.path.join(HERE, f"{n}.png")
    snap(img).save(p, optimize=True)
    shutil.copy(p, os.path.join(HERE, "..", "..", "images", f"{n}.png"))

# ---------------------------------------------------------------- 1 nanosecond
def nanosecond():
    """Grace Hopper (b. 9 Dec 1906) handed out 11.8-inch wires: one light-nanosecond.
    The panel's active area is 84.8 mm wide = 400 px, so 299.79 mm = 1414.1 px.
    The wire below is exactly that long."""
    px_per_mm = W / 84.8
    target = 299.792458 * px_per_mm
    S = 3
    def path(r):
        t = np.linspace(0, 1, 6000)
        # a lazy coil: drifts left to right while looping three and a bit times
        x = 96 + 212 * t + r * np.sin(2 * math.pi * 3.25 * t + 0.4)
        y = 148 + 22 * np.sin(2 * math.pi * 0.8 * t + 2.2) - r * 0.92 * np.cos(2 * math.pi * 3.25 * t + 0.4)
        return x, y
    def length(r):
        x, y = path(r); return np.hypot(np.diff(x), np.diff(y)).sum()
    lo, hi = 5.0, 120.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if length(mid) < target: lo = mid
        else: hi = mid
    x, y = path(lo)
    seg = np.hypot(np.diff(x), np.diff(y)); s = np.concatenate([[0], np.cumsum(seg)])
    img = Image.new("RGB", (W * S, H * S), WHT); d = ImageDraw.Draw(img)
    pts = [(a * S, b * S) for a, b in zip(x, y)]
    # centimetre ticks along the wire, every fifth one longer
    cm = 10 * px_per_mm
    for k in range(0, 30):
        i = min(int(np.searchsorted(s, k * cm)), len(x) - 2)
        tx, ty = x[i + 1] - x[i], y[i + 1] - y[i]; n = math.hypot(tx, ty)
        nx, ny = -ty / n, tx / n
        L = 7 if k % 5 == 0 else 4
        d.line([(x[i] - nx * L) * S, (y[i] - ny * L) * S, (x[i] + nx * L) * S, (y[i] + ny * L) * S], fill=K, width=S)
    d.line(pts, fill=K, width=3 * S, joint="curve")
    # stripped ends in red
    for sl in (slice(0, 150), slice(-150, None)):
        d.line(pts[sl], fill=RED, width=3 * S, joint="curve")
    for i in (0, -1):
        d.ellipse([pts[i][0] - 5, pts[i][1] - 5, pts[i][0] + 5, pts[i][1] + 5], fill=RED)
    img = img.resize((W, H), Image.LANCZOS)
    a = np.asarray(img).astype(int)          # hard threshold keeps the line crisp
    out = np.full((H, W, 3), 255, np.uint8)
    dark = a.sum(-1) < 480
    redm = (a[:, :, 0] > 150) & (a[:, :, 1] < 140)
    out[dark] = K; out[redm] = RED
    img = Image.fromarray(out); d = ImageDraw.Draw(img)
    d.text((14, 10), "1 ns", font=font("DejaVuSerif-Bold", 40), fill=K)
    d.text((126, 17), "of light, actual size", font=font("DejaVuSerif-Italic", 15), fill=K)
    d.text((127, 36), "29.98 cm of wire, ticked in centimetres", font=font("DejaVuSans", 10), fill=K)
    d.text((14, 262), "Grace Hopper, born 9 December 1906, kept a bundle of these", font=font("DejaVuSans", 10), fill=K)
    d.text((14, 276), "to show admirals why satellites are slow.", font=font("DejaVuSans", 10), fill=K)
    d.text((W - 14, 276), "120", font=font("DejaVuSans-Bold", 10), fill=RED, anchor="ra")
    return img

# ---------------------------------------------------------------- 2 the demo
def demo():
    """Lissitzky's red wedge, redrawn as the pointer Engelbart showed on 9 Dec 1968."""
    S = 4
    img = Image.new("RGB", (W * S, H * S), WHT); d = ImageDraw.Draw(img)
    P = lambda pts: [(px * S, py * S) for px, py in pts]
    d.polygon(P([(175, 0), (400, 0), (400, 300), (255, 300)]), fill=K)      # black field
    d.ellipse([s * S for s in (196, 62, 372, 238)], fill=WHT)               # the white circle
    # the pointer: classic arrow-cursor outline, rotated to drive into the circle
    cur = [(0, 0), (0, 17), (4, 13.2), (7, 20), (9.6, 18.8), (6.7, 12.2), (12, 12)]
    sc, ang = 8.6, math.radians(-12)
    tipx, tipy = 262, 168
    def tf(p):
        px, py = p[0] * sc, -p[1] * sc
        return (tipx + px * math.cos(ang) - py * math.sin(ang), tipy + px * math.sin(ang) + py * math.cos(ang))
    d.polygon(P([tf(p) for p in cur]), fill=RED)
    # debris and rules
    d.line(P([(20, 262), (150, 214)]), fill=K, width=3 * S)
    d.line(P([(28, 276), (120, 242)]), fill=RED, width=2 * S)
    for (cx, cy, w, h, a, c) in [(52, 52, 34, 9, -20, K), (96, 30, 16, 16, 12, RED),
                                 (372, 262, 22, 22, 40, RED), (300, 276, 50, 5, -14, WHT)]:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = [(cx + u * ca - v * sa, cy + u * sa + v * ca) for u, v in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))]
        d.polygon(P(q), fill=c)
    for i in range(7):                                                      # a ladder of dashes, like scan lines
        d.line(P([(300 + i * 9, 250 - i * 5), (306 + i * 9, 252 - i * 5)]), fill=WHT, width=S)
    def rtext(txt, f, fill, xy, ang):
        t = Image.new("L", (900 * 1, 160), 0); ImageDraw.Draw(t).text((4, 4), txt, font=f, fill=255)
        t = t.crop(t.getbbox()).rotate(ang, expand=True, resample=Image.BICUBIC)
        img.paste(Image.new("RGB", t.size, fill), (int(xy[0] * S), int(xy[1] * S)), t)
    rtext("THE DEMO", font("DejaVuSans-Bold", 30 * S), K, (14, 96), 20)
    rtext("9 · XII · 1968", font("DejaVuSans-Bold", 11 * S), RED, (22, 178), 20)
    img = img.resize((W, H), Image.LANCZOS)
    a = np.asarray(img).astype(int)
    out = np.full((H, W, 3), 255, np.uint8)
    out[a.sum(-1) < 384] = K
    out[(a[:, :, 0] > 128) & (a[:, :, 1] < 128)] = RED
    img = Image.fromarray(out); d = ImageDraw.Draw(img)
    d.text((10, 284), "Engelbart shows the mouse, San Francisco", font=font("DejaVuSans", 9), fill=K)
    return img

# ---------------------------------------------------------------- 3 sandpile identity
def sandpile():
    """The identity element of the abelian sandpile group on a 400x300 grid:
    the one stable heap that, added to any recurrent heap, topples back to it."""
    def stab(a):
        a = a.copy()
        while True:
            t = a >> 2
            if not t.any(): return a
            a &= 3
            a[1:] += t[:-1]; a[:-1] += t[1:]; a[:, 1:] += t[:, :-1]; a[:, :-1] += t[:, 1:]
    cache = os.path.join(HERE, "sandpile_identity_400x300.npy")
    if os.path.exists(cache): e = np.load(cache)
    else:
        six = np.full((H, W), 6, np.int64)
        e = stab(six - stab(six)); np.save(cache, e)
    out = np.zeros((H, W, 3), np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    out[e == 3] = K
    out[e == 2] = WHT
    out[e == 1] = RED
    out[(e == 0)] = WHT
    out[(e == 0) & ((xx + yy) % 2 == 0)] = K
    return Image.fromarray(out)

# ---------------------------------------------------------------- 4 asanoha
def asanoha():
    """Hemp-leaf lattice: a triangular grid with every triangle's centre joined to its corners.
    The cell breathes -- lines swell toward one point -- and a red disc inverts what it covers."""
    S = 4
    a = 46.0; h = a * math.sqrt(3) / 2
    lines = set()
    def add(p, q):
        k = tuple(sorted([(round(p[0], 2), round(p[1], 2)), (round(q[0], 2), round(q[1], 2))])); lines.add(k)
    for j in range(-2, 9):
        for i in range(-2, 11):
            x0 = i * a + (a / 2 if j % 2 else 0) - 8; y0 = j * h - 14
            A, B, C = (x0, y0), (x0 + a, y0), (x0 + a / 2, y0 + h)
            D = (x0 + 1.5 * a, y0 + h)
            for tri in ((A, B, C), (B, D, C)):
                c = (sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3)
                for k in range(3):
                    add(tri[k], tri[(k + 1) % 3]); add(tri[k], c)
    fx, fy = 282, 118
    mask = Image.new("L", (W * S, H * S), 0); d = ImageDraw.Draw(mask)
    for p, q in lines:
        n = 14
        for k in range(n):
            u0, u1 = k / n, (k + 1) / n
            xa, ya = p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0
            xb, yb = p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1
            dist = math.hypot((xa + xb) / 2 - fx, (ya + yb) / 2 - fy)
            wd = 0.9 + 5.2 * math.exp(-(dist / 120) ** 2)
            d.line([xa * S, ya * S, xb * S, yb * S], fill=255, width=max(1, int(round(wd * S))))
            r = wd * S / 2
            d.ellipse([xb * S - r, yb * S - r, xb * S + r, yb * S + r], fill=255)
    m = np.asarray(mask.resize((W, H), Image.LANCZOS)) > 127
    yy, xx = np.mgrid[0:H, 0:W]
    disc = (xx - fx) ** 2 + (yy - fy) ** 2 < 74 ** 2
    out = np.full((H, W, 3), 255, np.uint8)
    out[m] = K
    out[disc & ~m] = RED
    out[disc & m] = WHT
    img = Image.fromarray(out); d = ImageDraw.Draw(img)
    d.rectangle([12, 232, 54, 288], fill=WHT, outline=K)
    d.text((33, 246), "麻", font=ImageFont.truetype(JP, 22), fill=K, anchor="mm")
    d.text((33, 273), "葉", font=ImageFont.truetype(JP, 22), fill=RED, anchor="mm")
    return img

# ---------------------------------------------------------------- 5 apricity
def apricity():
    """Word of the day. A low sun behind the word; the letters throw long hatched shadows."""
    S = 3
    f = font("DejaVuSerif-Bold", 62 * S)
    word = "apricity"
    txt = Image.new("L", (W * S, H * S), 0); td = ImageDraw.Draw(txt)
    base = 132 * S
    td.text((W * S // 2, base), word, font=f, fill=255, anchor="ms")
    t = np.asarray(txt) > 127
    # shadow: every lit pixel at height u above the baseline lands at baseline + 1.9u, sheared right
    sh = np.zeros_like(t)
    ys, xs = np.nonzero(t)
    u = base - ys
    for stretch in np.linspace(0, 1, 5):
        k = 1.9 + 0.012 * stretch
        ny = (base + u * k + stretch).astype(int); nx = (xs + u * 0.55).astype(int)
        ok = (ny >= 0) & (ny < H * S) & (nx >= 0) & (nx < W * S)
        sh[ny[ok], nx[ok]] = True
    shimg = Image.fromarray((sh * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    shm = np.asarray(shimg) > 100
    tm = np.asarray(txt.resize((W, H), Image.LANCZOS)) > 127
    yy, xx = np.mgrid[0:H, 0:W]
    out = np.full((H, W, 3), 255, np.uint8)
    sun = (xx - 96) ** 2 + (yy - 104) ** 2 < 47 ** 2
    out[sun & (yy < 132)] = RED
    # shadows as horizontal hatching that thins with distance from the letters
    gap = np.clip(2 + (yy - 132) // 22, 2, 6)
    hatch = (yy - 132) % gap == 0
    out[shm & hatch & (yy > 132)] = K
    out[tm] = K
    out[132:134, 16:W - 16] = K
    img = Image.fromarray(out); d = ImageDraw.Draw(img)
    d.text((18, 14), "word for the ninth of December", font=font("DejaVuSans", 10), fill=K)
    d.text((W - 18, 14), "sun 12 days from turning", font=font("DejaVuSans", 10), fill=RED, anchor="ra")
    d.text((18, 262), "n. the warmth of the sun in winter.", font=font("DejaVuSerif-Italic", 13), fill=K)
    d.text((18, 280), "Latin apricus, 'warmed by the sun'  ·  Cockeram's Dictionarie, 1623", font=font("DejaVuSans", 9), fill=K)
    return img

if __name__ == "__main__":
    for n, fn in enumerate([nanosecond, demo, sandpile, asanoha, apricity], 1):
        save(fn(), n); print("done", n, fn.__name__)
