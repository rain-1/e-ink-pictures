#!/usr/bin/env python3
"""2026-12-02 — "the point".  Five pictures for a 400x300 black/white/red e-ink panel.

Run from the repo root:  python3 archive/2026-12-02/generate.py
Writes images/1..5.png and archive/2026-12-02/1..5.png
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 400, 300
K, P, R = (0, 0, 0), (255, 255, 255), (255, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

DJ = "/usr/share/fonts/truetype/dejavu/"
FF = "/usr/share/fonts/truetype/freefont/"
F = {
    "mono": DJ + "DejaVuSansMono.ttf", "monob": DJ + "DejaVuSansMono-Bold.ttf",
    "sans": DJ + "DejaVuSans.ttf", "sansb": DJ + "DejaVuSans-Bold.ttf",
    "black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "ital": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "fsi": FF + "FreeSerifItalic.ttf", "fsbi": FF + "FreeSerifBoldItalic.ttf",
}


def font(k, s):
    return ImageFont.truetype(F[k], s)


def draw1(img):
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    return d


def save(arr_or_img, n):
    img = arr_or_img if isinstance(arr_or_img, Image.Image) else Image.fromarray(arr_or_img, "RGB")
    a = np.asarray(img.convert("RGB")).astype(int)
    pal = np.array([K, P, R])
    idx = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1).astype(np.uint8)
    out = Image.fromarray(idx, "P")
    out.putpalette(list(K) + list(P) + list(R) + [0, 0, 0] * 253)
    for d in (os.path.join(ROOT, "images"), HERE):
        out.save(os.path.join(d, f"{n}.png"), optimize=True)


def vnoise(rng, shape, cells, octaves=4):
    h, w = shape
    out = np.zeros(shape)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = max(2, int(cells[0] * 2 ** o)), max(2, int(cells[1] * 2 ** o))
        g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8))
        out += amp * np.asarray(g.resize((w, h), Image.BICUBIC)) / 255.0
        tot += amp
        amp *= 0.5
    return out / tot


def mask3(fn, blur=0.0):
    """Draw with fn(draw, s) on a 3x L mask, return float 0..1 at 1x."""
    s = 3
    m = Image.new("L", (W * s, H * s), 0)
    fn(ImageDraw.Draw(m), s)
    if blur:
        m = m.filter(ImageFilter.GaussianBlur(blur * s))
    return np.asarray(m.resize((W, H), Image.LANCZOS)).astype(float) / 255.0


def S(pts, s):
    return [(x * s, y * s) for x, y in pts]


YY, XX = np.mgrid[0:H, 0:W].astype(float)


# ---------------------------------------------------------------- 1. Conté
def pic1():
    """Seurat, b. 2 Dec 1859: one large figure rubbed in 'conté' on laid paper."""
    rng = np.random.default_rng(18591202)

    body = [(221, 284), (225, 232), (231, 182), (238, 143), (234, 126), (229, 109), (233, 95),
            (243, 86), (250, 83), (250, 70), (261, 70), (262, 83), (271, 88), (275, 101),
            (273, 121), (267, 138), (281, 142), (295, 154), (304, 174), (307, 200), (306, 284)]

    def figure(d, s):
        d.polygon(S(body, s), fill=255)
        d.ellipse([240 * s, 46 * s, 263 * s, 74 * s], fill=255)                 # head
        d.ellipse([255 * s, 50 * s, 272 * s, 68 * s], fill=255)                 # chignon
        d.polygon(S([(228, 47), (240, 41), (262, 38), (274, 44), (262, 49), (240, 51)], s), fill=255)  # brim
        d.polygon(S([(243, 44), (245, 31), (256, 27), (266, 32), (266, 43)], s), fill=255)            # crown
        d.ellipse([262 * s, 24 * s, 274 * s, 36 * s], fill=255)                 # flowers
        d.line(S([(247, 92), (239, 126), (220, 114)], s), fill=255, width=10 * s, joint="curve")      # arm
        d.ellipse([213 * s, 107 * s, 226 * s, 120 * s], fill=255)               # hand

    def parasol(d, s):
        d.line(S([(222, 116), (200, 26)], s), fill=255, width=3 * s)
        d.chord([150 * s, 8 * s, 250 * s, 78 * s], 188, 350, fill=255)

    def trunk(d, s):
        d.polygon(S([(52, 300), (60, 220), (64, 150), (74, 80), (90, 0), (106, 0), (92, 84),
                     (84, 150), (82, 222), (86, 300)], s), fill=255)
        d.line(S([(80, 96), (120, 52), (150, 0)], s), fill=255, width=7 * s, joint="curve")

    Fm = mask3(figure, 1.0)
    Pm = mask3(parasol, 0.8)
    Tm = mask3(trunk, 1.4)
    halo = np.clip(mask3(lambda d, s: (figure(d, s), parasol(d, s)), 16) * 1.9, 0, 1)

    n1 = vnoise(rng, (H, W), (5, 4), 4)
    n2 = vnoise(rng, (H, W), (14, 3), 3)
    D = 0.30 + 0.10 * (1 - YY / H) + 0.16 * (n1 - 0.5)                            # air
    far = np.exp(-((YY - 146 - 5 * (n2 - 0.5)) / 7.0) ** 2)
    D = np.maximum(D, 0.62 * far)                                                 # far bank
    water = (YY > 153) & (YY < 214)
    D = np.where(water, 0.10 + 0.10 * n2 + 0.10 * ((YY - 153) / 61) ** 2, D)
    grass = np.clip((YY - 208) / 14, 0, 1)
    D = D * (1 - grass) + grass * (0.50 + 0.34 * (YY - 208) / 92 + 0.2 * (n1 - 0.5))
    # foliage mass, top left and a little top right
    fol = np.clip(1.5 * vnoise(rng, (H, W), (6, 6), 3) - 0.35, 0, 1) * np.clip((95 - YY) / 80, 0, 1)
    fol *= np.clip((190 - XX) / 120, 0, 1) + 0.6 * np.clip((XX - 330) / 60, 0, 1)
    D = np.maximum(D, 0.86 * np.clip(fol * 1.6, 0, 1))
    # irradiation: paper left almost bare round the dark figure
    D = D * (1 - 0.80 * halo)
    # long shadow on the grass
    def shadow(d, s):
        d.polygon(S([(222, 282), (306, 282), (400, 262), (400, 250)], s), fill=255)
    D = np.maximum(D, 0.80 * mask3(shadow, 3))
    D = np.maximum(D, 0.90 * Tm)
    D = np.maximum(D, 0.93 * Pm)
    D = np.maximum(D, 0.97 * Fm)
    # crayon stroke direction
    D *= 1 + 0.10 * np.sin((XX * 0.8 + YY) * 0.55 + 7 * n1)
    # Michallet laid paper: fine laid rows, wider chain lines; the tooth refuses crayon
    tooth = rng.random((H, W))
    tooth = tooth * 0.86 + 0.14 * ((YY % 3) == 0) + 0.10 * ((XX % 27) < 1)
    ink = np.clip(D, 0, 1) ** 1.15 > tooth
    ink |= D > 0.93
    img = np.where(ink[..., None], K, P).astype(np.uint8)
    im = Image.fromarray(img, "RGB")
    d = draw1(im)
    # a collector's mark, the only red
    d.rectangle([14, 268, 44, 286], fill=P)
    d.rectangle([16, 270, 42, 284], outline=R)
    d.text((29, 277), "G.S", font=font("sansb", 9), fill=R, anchor="mm")
    save(im, 1)


# ---------------------------------------------------------------- 2. k = 1.0006
def pic2():
    """Chicago Pile-1, 2 Dec 1942: the trace that did not level off."""
    im = Image.new("RGB", (W, H), R)
    a = np.asarray(im).copy()
    x0, x1, y0, y1 = 20, 380, 84, 264
    for gx in range(x0, x1 + 1, 20):
        a[y0:y1 + 1:2, gx] = P
    for gy in range(y0, y1 + 1, 20):
        a[gy, x0:x1 + 1:2] = P
    im = Image.fromarray(a, "RGB")
    d = draw1(im)
    d.rectangle([x0, y0, x1, y1], outline=P)

    # the trace: each rod step rises and settles; the last one keeps going
    def level(x):
        steps = [(24, 0.05), (62, 0.10), (100, 0.16), (138, 0.23), (176, 0.31)]
        v = 0.02
        for xs, L in steps:
            if x >= xs:
                v = L - (L - v0(xs, steps)) * math.exp(-(x - xs) / 7.0)
        return v

    def v0(xs, steps):
        prev = 0.02
        for q, L in steps:
            if q < xs:
                prev = L
        return prev

    xc, xe = 214, 330
    pts_w, pts_k = [], []
    for x in range(x0 + 2, xc + 1):
        pts_w.append((x, y1 - 4 - level(x) * 170))
    tau = (xe - xc) / math.log(0.985 / 0.31)
    for x in range(xc, xe + 1):
        pts_k.append((x, y1 - 4 - 0.31 * math.exp((x - xc) / tau) * 170))
    drop = [(xe, pts_k[-1][1])] + [(x, y1 - 4 - (0.02 + 0.9 * math.exp(-(x - xe) / 2.2)) * 170) for x in range(xe + 1, x1 - 1)]
    d.line(pts_w, fill=P, width=3)
    d.line(drop, fill=P, width=3)
    d.line(pts_k, fill=K, width=5)
    for (x, y) in (pts_k[0], pts_k[-1]):
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=K)

    m = font("mono", 10)
    for xs in (24, 62, 100, 138, 176):
        d.line([(xs, y1 + 3), (xs, y1 + 8)], fill=P)
    d.line([(xc, y1 + 3), (xc, y1 + 8)], fill=K, width=2)
    d.text((24, y1 + 11), "a rod out: it rises, it settles", font=m, fill=P)
    d.text((24, y1 + 22), "(five times)", font=m, fill=P)
    # 28-minute bracket
    by = y1 + 14
    d.line([(xc, by), (xe, by)], fill=K, width=2)
    d.line([(xc, by - 4), (xc, by + 4)], fill=K, width=2)
    d.line([(xe, by - 4), (xe, by + 4)], fill=K, width=2)
    d.text(((xc + xe) // 2, by + 9), "28 minutes", font=font("monob", 10), fill=P, anchor="mm")
    d.text((xe + 6, y0 + 8), "rods", font=m, fill=P)
    d.text((xe + 6, y0 + 19), "in", font=m, fill=P)
    lab = "it does not settle"
    d.text((262, 168), lab, font=font("sansb", 11), fill=P, anchor="rm")

    d.text((18, 8), "k = 1.0006", font=font("black", 50), fill=P)
    d.text((382, 20), "CHICAGO PILE-1", font=font("monob", 10), fill=P, anchor="ra")
    d.text((382, 32), "WED 2 DEC 1942", font=m, fill=P, anchor="ra")
    d.text((382, 46), "about half a watt", font=m, fill=P, anchor="ra")
    d.text((20, 70), "neutron intensity on the galvanometer (redrawn, not to scale)", font=m, fill=P)
    save(im, 2)


# ---------------------------------------------------------------- 3. Constant bearing
def pic3():
    """Mercator, d. 2 Dec 1594: one compass bearing, on the globe and on his projection."""
    a = np.zeros((H, W, 3), np.uint8)
    cx, cy, Rg = 98, 132, 86
    lat0 = math.radians(48)

    def plot(x, y, c, r=0):
        x, y = int(round(x)), int(round(y))
        a[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1] = c

    def ortho(lat, lon):
        x = math.cos(lat) * math.sin(lon)
        y = math.cos(lat0) * math.sin(lat) - math.sin(lat0) * math.cos(lat) * math.cos(lon)
        z = math.sin(lat0) * math.sin(lat) + math.cos(lat0) * math.cos(lat) * math.cos(lon)
        return cx + Rg * x, cy - Rg * y, z

    psi = lambda lat: math.log(math.tan(math.pi / 4 + lat / 2))
    gd = lambda p: 2 * math.atan(math.exp(p)) - math.pi / 2

    for latd in range(-75, 90, 15):
        for i in range(0, 2400):
            lon = -math.pi + i * 2 * math.pi / 2400
            x, y, z = ortho(math.radians(latd), lon)
            if z > 0 and (latd == 0 or i % 2 == 0):
                plot(x, y, P)
    for lond in range(-180, 180, 15):
        for i in range(0, 1200):
            lat = -math.pi / 2 + i * math.pi / 1200
            if abs(math.degrees(lat)) > 75.01:
                continue
            x, y, z = ortho(lat, math.radians(lond))
            if z > 0 and i % 2 == 0:
                plot(x, y, P)
    for i in range(2000):
        t = i * 2 * math.pi / 2000
        plot(cx + Rg * math.cos(t), cy + Rg * math.sin(t), P)

    # the rhumb: lon = lon_s + tan(beta) * (psi - psi_s); a little under one turn of the chart
    lat_s, lat_e = math.radians(-30), math.radians(80)
    lon_s, lon_e = math.radians(-172), math.radians(172)
    tb = (lon_e - lon_s) / (psi(lat_e) - psi(lat_s))
    beta = math.degrees(math.atan(tb))
    N = 30000
    p_end = psi(math.radians(89.6))
    for i in range(N):
        p = psi(lat_s) + (p_end - psi(lat_s)) * i / N
        lat, lon = gd(p), lon_s + tb * (p - psi(lat_s))
        x, y, z = ortho(lat, lon)
        if z > 0.0:
            plot(x, y, R, 1)
    x, y, z = ortho(math.pi / 2, 0)
    plot(x, y, P, 2)

    # the chart, all 360 degrees of it
    mx0, mx1 = 200, 390
    sc = (mx1 - mx0) / (2 * math.pi)
    top = 64
    eq = top + sc * psi(lat_e)
    my = lambda lat: eq - sc * psi(lat)
    mxf = lambda lon: mx0 + sc * (lon + math.pi)
    bot = int(round(my(lat_s)))
    for lond in range(-180, 181, 15):
        x = int(round(mxf(math.radians(lond))))
        a[top:bot + 1:(1 if abs(lond) == 180 else 2), x] = P
    for latd in list(range(-30, 76, 15)) + [80]:
        y = int(round(my(math.radians(latd))))
        a[y, mx0:mx1 + 1:(1 if latd in (0, -30, 80) else 2)] = P
    im = Image.fromarray(a, "RGB")
    d = draw1(im)
    A = (mxf(lon_s), my(lat_s))
    B = (mxf(lon_e), my(lat_e))
    d.line([A, B], fill=R, width=3)
    d.ellipse([A[0] - 3, A[1] - 3, A[0] + 3, A[1] + 3], fill=R)
    m = font("mono", 10)
    d.text((mx0 - 1, top - 14), "80\u00b0 N", font=m, fill=P)
    d.text((mx1, top - 14), "no pole on this chart", font=m, fill=P, anchor="ra")
    d.text((mx0 - 1, bot + 4), "30\u00b0 S", font=m, fill=P)
    d.text((cx, 240), "on the globe, a spiral", font=font("ital", 15), fill=P, anchor="mm")
    d.text((295, bot + 27), "on his chart, a ruled line", font=font("ital", 15), fill=P, anchor="mm")
    d.text((295, 210), f"N {beta:.0f}\u00b0 E", font=font("black", 30), fill=R, anchor="mm")
    d.text((295, 234), "and never touch the helm", font=m, fill=P, anchor="mm")
    d.text((200, 270), "GERARDUS MERCATOR", font=font("sansb", 11), fill=P, anchor="mm")
    d.text((200, 284), "d. Duisburg, 2 December 1594", font=m, fill=P, anchor="mm")
    save(im, 3)
    return beta


# ---------------------------------------------------------------- 4. Blood
def pic4():
    """John Brown's last note, Charlestown, Friday 2 Dec 1859."""
    im = Image.new("RGB", (W, H), K)
    d = draw1(im)
    f = font("fsi", 27)
    lines = ["I John Brown am now quite", "certain that the crimes of this",
             "guilty land will never be", "purged away but with"]
    y = 12
    for ln in lines:
        d.text((20, y), ln, font=f, fill=P)
        y += 30
    fb = font("fsbi", 150)
    bb = d.textbbox((0, 0), "Blood.", font=fb)
    d.text((200 - (bb[0] + bb[2]) / 2, 268 - bb[3]), "Blood.", font=fb, fill=R)
    d.text((200, 286), "HIS LAST NOTE - CHARLESTOWN, VIRGINIA - FRI 2 DEC 1859",
           font=font("mono", 10), fill=P, anchor="mm")
    save(im, 4)


# ---------------------------------------------------------------- 5. Le soleil d'Austerlitz
def pic5():
    """Austerlitz, 2 Dec 1805: the sun comes through the fog; a line-screen engraving."""
    rng = np.random.default_rng(18051202)
    n1 = vnoise(rng, (H, W), (5, 3), 4)
    n2 = vnoise(rng, (H, W), (9, 2), 3)
    sx, sy, sr = 262, 112, 60
    rs = np.hypot(XX - sx, YY - sy)
    T = 0.62 - 0.30 * (YY / 170) + 0.10 * (n1 - 0.5)
    T -= 0.34 * np.exp(-np.clip(rs - sr, 0, None) / 46.0)          # glow
    # the heights: a long low ridge
    ridge_y = 158 - 20 * np.exp(-((XX - 150) / 120.0) ** 2) - 9 * np.exp(-((XX - 330) / 60.0) ** 2) + 5 * (n2[80] - 0.5)
    T = np.where(YY > ridge_y, 1.0, T)
    # fog rising from the valley, in bands
    fog = np.clip((YY - ridge_y - 12 + 8 * (n2 - 0.5) * 2) / 22.0, 0, 1)
    fog = np.clip(fog * (0.86 + 0.14 * np.sin(YY / 5.0 + 9 * n2)) * 1.12, 0, 1)
    for wy, wx, wl in ((126, 300, 90), (139, 215, 120)):                       # two thin wisps across the sun
        wisp = np.clip(1 - np.abs(YY - wy - 3 * np.sin(XX / 30.0)) / 3.0, 0, 1) * np.clip(1 - np.abs(XX - wx) / wl, 0, 1) ** 0.5
        fog = np.maximum(fog, wisp * (YY < ridge_y - 2))
    Tf = np.clip(T, 0, 1) * (1 - fog)
    wob = 1.4 * np.sin(XX / 41.0 + 3 * n1) + 0.6 * np.sin(XX / 13.0 + YY / 50.0)
    ph = np.abs(((YY + wob) % 4.0) - 1.5)
    ink = ph < Tf * 2.0 + 0.10 * (rng.random((H, W)) - 0.5) * (Tf > 0.04)
    a = np.where(ink[..., None], K, P).astype(np.uint8)
    # the sun: solid red, cut into lines where the fog crosses it
    sun = rs < sr
    sunink = (fog < 0.05) | (ph < (1 - fog) * 2.0)
    a[sun & sunink] = R
    a[sun & ~sunink] = P
    a[sun & (YY > ridge_y) & ink] = K

    # the column coming up out of the fog: shakos, shoulders and a hedge of bayonets
    r2 = np.random.default_rng(1805)

    def soldiers(d, s):
        for rank, (yb, k, step, off) in enumerate(((246, 0.95, 31, 6), (262, 1.2, 40, 24))):
            for x in range(off, 420, step):
                x += int(r2.integers(-3, 4)); y = yb + int(r2.integers(-4, 5))
                def q(px, py):
                    return ((x + px * k) * s, (y + py * k) * s)
                d.polygon([q(-17, 70), q(-17, 22), q(-9, 15), q(9, 15), q(17, 22), q(17, 70)], fill=255)  # shoulders
                d.ellipse([q(-6, 0)[0], q(0, 2)[1], q(6, 0)[0], q(0, 16)[1]], fill=255)                 # head
                d.polygon([q(-6, 7), q(-8, -11), q(8, -11), q(6, 7)], fill=255)                         # shako
                d.polygon([q(-2, -11), q(-3, -21), q(0, -24), q(3, -21), q(2, -11)], fill=255)          # plume
                d.line([q(14, 40), q(19, -30)], fill=255, width=max(2, int(2.6 * k * s)))               # musket
                d.line([q(19, -30), q(21, -54)], fill=255, width=max(2, int(1.0 * k * s)))              # bayonet
    Sm = mask3(soldiers) > 0.5
    a[Sm] = K
    # white collars so the heads stay separate from the mass
    veil = ((YY > 272) & (YY % 4 == 0)) | ((YY > 286) & (YY % 2 == 0))         # fog over their backs
    a[veil] = P
    im = Image.fromarray(a, "RGB")
    d = draw1(im)
    d.rectangle([8, 8, 160, 41], fill=P)
    d.text((14, 10), "le soleil d’Austerlitz", font=font("ital", 15), fill=K)
    d.text((14, 28), "2 DEC 1805, ABOUT EIGHT", font=font("mono", 10), fill=K)
    save(im, 5)


if __name__ == "__main__":
    pic1(); pic2(); b = pic3(); pic4(); pic5()
    print("bearing", b)
    sheet = Image.new("RGB", (W * 2 + 30, H * 3 + 40), (120, 120, 120))
    for i in range(5):
        sheet.paste(Image.open(os.path.join(HERE, f"{i+1}.png")).convert("RGB"), (10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)))
    out = os.environ.get("SHEET")
    if out:
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out)
