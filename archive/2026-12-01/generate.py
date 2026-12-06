#!/usr/bin/env python3
"""2026-12-01 — "through".  Five pictures for a 400x300 black/white/red e-ink panel.

Run from the repo root:  python3 archive/2026-12-01/generate.py
Writes images/1..5.png and archive/2026-12-01/1..5.png
"""
import math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 400, 300
K, P, R = (0, 0, 0), (255, 255, 255), (255, 0, 0)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

DJ = "/usr/share/fonts/truetype/dejavu/"
F = {
    "mono": DJ + "DejaVuSansMono.ttf", "monob": DJ + "DejaVuSansMono-Bold.ttf",
    "sans": DJ + "DejaVuSans.ttf", "sansb": DJ + "DejaVuSans-Bold.ttf",
    "black": "/usr/share/fonts/opentype/inter/Inter-Black.otf",
    "ital": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
}


def font(k, s):
    return ImageFont.truetype(F[k], s)


def draw1(img):
    d = ImageDraw.Draw(img)
    d.fontmode = "1"
    return d


def snap(img):
    """Force every pixel to the nearest of the three inks."""
    a = np.asarray(img.convert("RGB")).astype(int)
    pal = np.array([K, P, R])
    idx = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)
    return Image.fromarray(pal[idx].astype(np.uint8), "RGB")


def save(img, n):
    img = snap(img)
    pal = Image.new("P", (1, 1))
    pal.putpalette(list(K) + list(P) + list(R) + [0, 0, 0] * 253)
    out = img.quantize(palette=pal, dither=Image.Dither.NONE)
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


# ---------------------------------------------------------------- 1. Breakthrough
def breakthrough():
    rng = np.random.default_rng(19901201)
    cx, cy, f = 200.0, 122.0, 280.0
    Rt, Yf, Zend = 2.4, 1.44, 5.0
    y, x = np.mgrid[0:H, 0:W].astype(float)
    dx, dy = x - cx, y - cy
    rho = np.hypot(dx, dy) + 1e-6
    Zw = Rt * f / rho
    Zf = np.where(dy > 1, Yf * f / np.maximum(dy, 1e-6), 1e9)
    Z = np.minimum(Zw, Zf)
    floor = Zf < Zw
    face = Z >= Zend
    Zc = np.minimum(Z, Zend)
    X, Y = dx * Zc / f, dy * Zc / f
    hx, hy = 0.32, -0.07                       # the hole, metres on the chalk face
    d = np.sqrt((X - hx) ** 2 + (Y - hy) ** 2 + (Zend - Zc) ** 2)
    T = np.clip(1.9 / np.maximum(d, 0.3) ** 1.5, 0, 0.9)
    # lining rings and staggered segment joints
    ring = Z / 0.9
    th = np.arctan2(dy, dx)
    seg = (th / (math.pi / 3) + 0.5 * (np.floor(ring) % 2)) % 1.0
    joint = ((ring % 1.0) < 0.07) | (seg < 0.03)
    wallT = T * np.where(joint, 0.12, 1.0) * (0.75 + 0.5 * vnoise(rng, (H, W), (40, 30), 3))
    # floor: a construction railway
    sleeper = ((Z / 0.62) % 1.0) < 0.3
    rail = (np.abs(np.abs(X) - 0.45) < 0.035)
    floorT = T * np.where(sleeper & (np.abs(X) < 0.7), 0.25, 0.7)
    floorT = np.where(rail, np.clip(T * 3.2 + 0.1, 0, 1), floorT)
    tone = np.where(floor, floorT, wallT)
    # the chalk face and its ragged hole
    ang = np.arctan2(Y - hy, X - hx)
    rr = np.hypot(X - hx, Y - hy)
    rh = 0.74 * (1 + 0.16 * np.sin(3 * ang + 0.6) + 0.09 * np.sin(7 * ang + 1.9) + 0.06 * np.sin(13 * ang))
    chalk = vnoise(rng, (H, W), (30, 22), 4)
    faceT = 0.05 + 0.95 * np.exp(-np.maximum(rr - rh, 0) / 0.8) * (0.5 + 0.8 * chalk)
    tone = np.where(face, faceT, tone)
    hole = face & (rr < rh)
    # dust in the beam: a faint cone toward the viewer
    beam = 0.0
    tone = np.clip(tone + np.where(face, 0, beam), 0, 1)
    ink = rng.random((H, W)) < tone ** 1.15
    ink |= hole
    a = np.zeros((H, W, 3), np.uint8)
    a[ink] = 255
    img = Image.fromarray(a, "RGB")

    # the two men: drawn at 3x on a mask, then composited hard-edged
    S = 3
    m = Image.new("L", (W * S, H * S), 0)
    md = ImageDraw.Draw(m)
    sc = f / 4.5                                # px per metre where the near man stands
    gx, gy = cx - 56, cy + Yf * sc              # his feet

    def pt(u, v):                               # u metres right of his feet, v metres up
        return ((gx + u * sc) * S, (gy - v * sc) * S)

    def limb(pts, wd):
        q = [pt(*p) for p in pts]
        md.line(q, fill=255, width=int(wd * sc * S), joint="curve")
        for p in q:
            r = wd * sc * S / 2
            md.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)

    # near man, in profile, leaning in with his right arm through the hole
    limb([(-0.16, 0.0), (-0.12, 0.47), (0.02, 0.92)], 0.17)            # back leg
    limb([(0.30, 0.0), (0.24, 0.46), (0.10, 0.92)], 0.17)             # front leg
    md.polygon([pt(-0.10, 0.88), pt(0.22, 0.88), pt(0.42, 1.46), pt(0.10, 1.52)], fill=255)  # torso
    limb([(0.30, 1.42), (0.62, 1.38), (0.97, 1.47)], 0.12)            # reaching arm
    limb([(0.14, 1.44), (0.02, 1.12), (0.16, 0.90)], 0.11)            # other arm
    hcx, hcy = pt(0.40, 1.66)
    hr = 0.115 * sc * S
    md.ellipse([hcx - hr, hcy - hr, hcx + hr, hcy + hr], fill=255)    # head
    md.pieslice([hcx - hr * 1.25, hcy - hr * 1.5, hcx + hr * 1.25, hcy + hr * 0.9], 180, 360, fill=255)  # helmet
    md.rectangle([hcx - hr * 1.2, hcy - hr * 0.42, hcx + hr * 1.9, hcy - hr * 0.2], fill=255)           # brim
    md.rectangle([pt(-0.24, 0.05)[0], pt(0, 0.07)[1], pt(-0.02, 0)[0], pt(0, 0)[1]], fill=255)          # boots
    md.rectangle([pt(0.22, 0.05)[0], pt(0, 0.07)[1], pt(0.46, 0)[0], pt(0, 0)[1]], fill=255)
    # the other man, seen through the hole from the far side
    limb([(1.52, 1.40), (1.28, 1.40), (1.04, 1.47)], 0.11)            # his arm
    md.polygon([pt(1.46, 1.00), pt(1.86, 1.00), pt(1.80, 1.52), pt(1.48, 1.50)], fill=255)
    h2x, h2y = pt(1.60, 1.68)
    md.ellipse([h2x - hr, h2y - hr, h2x + hr, h2y + hr], fill=255)
    md.pieslice([h2x - hr * 1.25, h2y - hr * 1.5, h2x + hr * 1.25, h2y + hr * 0.9], 180, 360, fill=255)
    md.rectangle([h2x - hr * 1.9, h2y - hr * 0.42, h2x + hr * 1.2, h2y - hr * 0.2], fill=255)
    m1 = m.resize((W, H), Image.LANCZOS).point(lambda v: 255 if v > 120 else 0)
    far = Image.fromarray((hole * 255).astype(np.uint8))             # far man only shows inside the hole
    near_box = Image.new("L", (W, H), 0)
    ImageDraw.Draw(near_box).rectangle([0, 0, int(gx + 1.0 * sc), H], fill=255)
    from PIL import ImageChops
    fig = ImageChops.lighter(ImageChops.multiply(m1, near_box), ImageChops.multiply(m1, far))
    rim = ImageChops.subtract(fig.filter(ImageFilter.MaxFilter(3)), fig)
    img.paste(K, mask=fig.filter(ImageFilter.MaxFilter(5)))
    img.paste(P, mask=ImageChops.multiply(rim, far.filter(ImageFilter.MaxFilter(41))))
    img.paste(K, mask=fig)
    # the handshake
    hxp, hyp = gx + 1.005 * sc, gy - 1.47 * sc
    d = ImageDraw.Draw(img)
    d.ellipse([hxp - 8, hyp - 8, hxp + 8, hyp + 8], fill=P)
    d.ellipse([hxp - 6, hyp - 6, hxp + 6, hyp + 6], fill=R)
    # caption
    d = draw1(img)
    d.rectangle([0, 268, W, H], fill=K)
    d.text((200, 276), "1 DEC 1990  ·  THE TWO HEADINGS MEET UNDER THE CHANNEL", font=font("mono", 10), fill=P, anchor="mm")
    d.text((200, 289), "about 22 km out from England, 16 km out from France", font=font("mono", 10), fill=P, anchor="mm")
    save(img, 1)


# ---------------------------------------------------------------- 2. 1729
def taxicab():
    a = np.full((H, W, 3), 255, np.uint8)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    hx, V = 5.4, 6.2
    base = 232.0

    def cube(n, left, red=False):
        ox = left + n * hx                       # screen x of the vertical front edge
        oy = base - n * hx - n * V + n * V       # y of top-face back corner + n*V ... see below
        top0 = base - n * hx - n * V             # y of the top face's far corner
        u = (x - ox) / hx                        # a - b
        # top face
        s = (y - top0) / (hx / 2)                # a + b
        ta, tb = (s + u) / 2, (s - u) / 2
        top = (ta >= 0) & (tb >= 0) & (ta <= n) & (tb <= n)
        # left face (b = n): a = u + n, z from y
        la = u + n
        lz = ((la + n) * hx / 2 - (y - top0)) / V + n
        lf = (la >= 0) & (la <= n) & (lz >= 0) & (lz <= n) & ~top
        # right face (a = n): b = n - u
        rb = n - u
        rz = ((rb + n) * hx / 2 - (y - top0)) / V + n
        rf = (rb >= 0) & (rb < n) & (rz >= 0) & (rz <= n) & ~top & ~lf

        def grid(p, q, tp, tq):
            return ((p % 1.0) < tp) | ((q % 1.0) < tq) | (p > n - tp) | (q > n - tq)
        gt = grid(ta, tb, 1.3 / hx, 1.3 / hx)
        gl = grid(la, lz, 1.0 / hx, 1.0 / V)
        gr = grid(rb, rz, 1.0 / hx, 1.0 / V)
        if red:
            a[top] = P
            a[top & gt] = K
            a[lf] = R
            a[rf] = R
            a[rf & (gr | (((x + y) % 2) == 0))] = K if False else R
            edge = (lf & ((la < 0.22) | (lz < 0.2) | (lz > n - 0.2))) | (rf & ((rb < 0.22) | (rz < 0.2) | (rz > n - 0.2))) | (lf & (la > n - 0.2))
            a[edge] = K
            return
        a[top] = P
        a[top & gt] = K
        a[lf] = K
        a[lf & gl & (la > 1.0 / hx) & (lz > 1.0 / V) & (la < n - 1.0 / hx) & (lz < n - 1.0 / V)] = P
        a[rf] = P
        a[rf & (((x + y) % 2) == 0)] = K
        a[rf & gr] = K

    w12, w1, w9, w10 = 2 * 12 * hx, 2 * hx, 2 * 9 * hx, 2 * 10 * hx
    x12 = 12
    x1 = x12 + w12 + 5
    xe = x1 + w1 + 9
    x9 = xe + 22 + 9
    x10 = x9 + w9 + 5
    cube(12, x12)
    cube(1, x1, red=True)
    cube(9, x9)
    cube(10, x10)
    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    ey = base - 40
    d.rectangle([xe, ey - 7, xe + 21, ey - 3], fill=K)
    d.rectangle([xe, ey + 3, xe + 21, ey + 7], fill=K)
    d.line([0, base + 1, W, base + 1], fill=K)
    fb = font("sansb", 14)
    for cxl, s, col in ((x12 + w12 / 2, "12³", K), (x1 + w1 / 2 + 2, "1³", R), (x9 + w9 / 2, "9³", K), (x10 + w10 / 2, "10³", K)):
        d.text((cxl, base + 15), s, font=fb, fill=col, anchor="mm")
    d.text((x1 - 10, base + 15), "+", font=fb, fill=K, anchor="mm")
    d.text((x10 - 2, base + 15), "+", font=fb, fill=K, anchor="mm")
    d.text((12, 6), "1729", font=font("black", 58), fill=K)
    fi = font("ital", 14)
    d.text((176, 16), "The number of the taxi was", font=fi, fill=K)
    d.text((176, 32), "“rather a dull one,” said Hardy.", font=fi, fill=K)
    d.text((176, 48), "Ramanujan knew better.", font=fi, fill=K)
    d.text((200, 281), "G. H. HARDY   7 FEB 1877 – 1 DEC 1947", font=font("mono", 10), fill=K, anchor="mm")
    save(img, 2)


# ---------------------------------------------------------------- 3. South of sixty
COAST = [  # (longitude E, latitude) round the continent, ice-shelf fronts included
    (0, -70), (10, -70), (20, -70), (30, -69.5), (38, -69.5), (45, -67.8), (52, -66), (57, -66.8), (63, -67.5),
    (69, -68), (71, -69.6), (74, -69.8), (77, -68.8), (82, -67), (90, -66.6), (95, -65.3), (100, -66), (105, -66.8),
    (110, -66.2), (118, -67), (125, -66.5), (130, -66.2), (136, -66.3), (142, -67), (146, -68), (150, -68.5),
    (156, -69.2), (162, -70.5), (166, -70.7), (170.5, -71.4), (169, -73.5), (165, -75.5), (164, -77.5), (170, -77.6),
    (180, -78.3), (-170, -78.6), (-162, -78.3), (-158, -77.2), (-152, -77), (-146, -75.6), (-138, -75), (-128, -74.4),
    (-120, -73.9), (-114, -74.2), (-108, -75), (-102, -74.8), (-100, -72.6), (-96, -72.4), (-92, -73), (-85, -73.2),
    (-78, -73), (-74, -72.2), (-76, -70.6), (-72, -69.2), (-68.5, -68), (-67.5, -66.8), (-65, -65.6), (-62.5, -64.5),
    (-59, -63.5), (-56.8, -63.3), (-57.5, -64.4), (-60.5, -65.2), (-62, -66.5), (-63.5, -68.5), (-61.5, -70.5),
    (-60.5, -72.5), (-61, -74.5), (-58, -75.6), (-52, -77), (-45, -77.9), (-40, -78), (-35.5, -78), (-32, -77),
    (-27, -76), (-24, -74.5), (-20, -73.4), (-15, -72.6), (-11, -71.2), (-6, -70.6),
]


def chaikin(pts, n=2):
    for _ in range(n):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
            out.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
        pts = out
    return pts


def sixty():
    S = 3
    cx, cy = 200, 150
    k = 132 / math.tan(math.radians(15))          # 60 S sits on a 132 px circle

    def proj(lon, lat):
        r = k * math.tan(math.radians((90 + lat) / 2))
        t = math.radians(lon)
        return (cx + r * math.sin(t), cy - r * math.cos(t))

    img = Image.new("RGB", (W * S, H * S), R)
    d = ImageDraw.Draw(img)
    land = chaikin([proj(*p) for p in COAST], 3)
    d.polygon([(x * S, y * S) for x, y in land], fill=P)
    img = snap(img.resize((W, H), Image.LANCZOS))
    lm = np.asarray(img)[:, :, 1] > 128
    a = np.asarray(img).copy()
    # a thin black coast, and the two great ice shelves as a quiet screen
    L = Image.fromarray((lm * 255).astype(np.uint8))
    coast = (np.asarray(L) > 0) & ~(np.asarray(L.filter(ImageFilter.MinFilter(3))) > 0)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    rr = np.hypot(x - cx, y - cy)
    lat = 2 * np.degrees(np.arctan(rr / k)) - 90
    lon = np.degrees(np.arctan2(x - cx, -(y - cy)))
    ross = lm & (lat > -85.2) & ((lon > 160) | (lon < -148)) & (lat < -77.3) & (np.abs(((lon + 360) % 360) - 186) < 28)
    ronne = lm & (lon > -82) & (lon < -33) & (lat < -74.6) & (lat > -82.5 + 0.06 * (lon + 60))
    shelf = (ross | ronne) & ((y % 3) == 0) & ((x + y // 3) % 2 == 0)
    a[coast] = K
    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    # the 60th parallel: black dashes, twelve of them heavier — one for each signature
    n = 96
    for i in range(n):
        t0 = 2 * math.pi * (i + 0.18) / n
        t1 = 2 * math.pi * (i + 0.82) / n
        pts = [(cx + 132 * math.sin(t), cy - 132 * math.cos(t)) for t in np.linspace(t0, t1, 6)]
        d.line(pts, fill=K, width=2)
    for i in range(12):
        t = 2 * math.pi * i / 12
        p0 = (cx + 127 * math.sin(t), cy - 127 * math.cos(t))
        p1 = (cx + 141 * math.sin(t), cy - 141 * math.cos(t))
        d.line([p0, p1], fill=P, width=3)
    # the pole
    d.line([cx - 4, cy, cx + 4, cy], fill=K)
    d.line([cx, cy - 4, cx, cy + 4], fill=K)
    fb = font("sansb", 11)
    fm = font("mono", 10)
    d.text((8, 8), "60° S", font=font("black", 22), fill=P)
    d.text((8, 268), "ANTARCTIC", font=fb, fill=P)
    d.text((8, 281), "TREATY", font=fb, fill=P)
    d.text((392, 268), "Washington", font=fb, fill=P, anchor="ra")
    d.text((392, 281), "1 Dec 1959", font=fb, fill=P, anchor="ra")
    d.text((392, 10), "twelve", font=fb, fill=P, anchor="ra")
    d.text((392, 23), "signatures", font=fb, fill=P, anchor="ra")
    save(img, 3)


# ---------------------------------------------------------------- 4. Inordinate fondness
def beetle(tile, S, cx, cy, p, rng):
    """One beetle from above, head up. All lengths in 1x pixels; drawn at S x."""
    d = ImageDraw.Draw(tile)
    L = p.get("L", 44)
    hl, pl = p.get("hl", 0.14) * L, p.get("pl", 0.24) * L
    el = L - hl - pl
    top = cy - L / 2
    ew, pw, hw = p.get("ew", 12), p.get("pw", 9), p.get("hw", 4.5)
    sh = p.get("sh", 0.85)
    ink = p.get("ink", K)

    def q(x, y):
        return (x * S, y * S)

    y_pro = top + hl
    y_ely = y_pro + pl

    def ely_w(t):
        t0 = p.get("t0", 0.22)
        tt = t0 + (1 - t0) * t
        return ew * math.sin(math.pi * tt ** sh) ** p.get("pt", 0.55)

    ts = np.linspace(0, 1, 40)
    right = [(cx + ely_w(t), y_ely + t * el) for t in ts]
    ely = right + [(2 * cx - x, y) for x, y in reversed(right)]

    def pro_w(t):
        return p.get("pw1", pw * 0.62) + (pw - p.get("pw1", pw * 0.62)) * t + p.get("pb", 0.12) * pw * math.sin(math.pi * t)
    pr = [(cx + pro_w(t), y_pro + t * (pl + 1)) for t in np.linspace(0, 1, 14)]
    pro = pr + [(2 * cx - x, y) for x, y in reversed(pr)]

    # legs first, so the body covers their roots
    ll = p.get("ll", 1.0)
    legs = [  # (attach y, [dx, dy] femur, tibia, tarsus)
        (y_pro + pl * 0.55, pro_w(0.55) - 1, [(6, -3), (4, -8), (2.5, -4.5)]),
        (y_ely + el * 0.14, ely_w(0.14) - 1, [(7, 1.5), (5, 6), (2, 5)]),
        (y_ely + el * 0.40, ely_w(0.40) - 1, [(6, 5), (3, 10), (1, 6)]),
    ]
    for ya, xa, segs in legs:
        for sg in (1, -1):
            x0, y0 = cx + sg * (xa - 2), ya
            pts = [(x0, y0)]
            for i, (ddx, ddy) in enumerate(segs):
                x0, y0 = x0 + sg * ddx * ll, y0 + ddy * ll
                pts.append((x0, y0))
            d.line([q(*pts[0]), q(*pts[1])], fill=K, width=int(2.3 * S))
            d.line([q(*pts[1]), q(*pts[2])], fill=K, width=int(1.5 * S))
            d.line([q(*pts[2]), q(*pts[3])], fill=K, width=S)
    # antennae
    at, al = p.get("ant", "thread"), p.get("al", 9)
    for sg in (1, -1):
        x0, y0 = cx + sg * hw * 0.7, top + hl * 0.45
        if at == "long":
            pts = [(x0 + sg * al * (0.45 * u + 0.5 * math.sin(u * 1.7)), y0 - al * 0.6 * math.sin(u * 3.0) + u * u * al * 1.5) for u in np.linspace(0, 1, 16)]
            d.line([q(*pt_) for pt_ in pts], fill=K, width=S)
        elif at == "club":
            x1, y1 = x0 + sg * al * 0.8, y0 - al * 0.5
            d.line([q(x0, y0), q(x1, y1)], fill=K, width=S)
            d.ellipse([q(x1 - 1.6, y1 - 1.6), q(x1 + 1.6, y1 + 1.6)], fill=K)
        elif at == "fan":
            x1, y1 = x0 + sg * al * 0.7, y0 - al * 0.45
            d.line([q(x0, y0), q(x1, y1)], fill=K, width=S)
            for j in range(3):
                d.line([q(x1, y1), q(x1 + sg * 3.5, y1 - 3 + j * 2.2)], fill=K, width=S)
        elif at == "elbow":
            ys = top - p.get("snout", 8) * 0.55
            xm, ym = cx + sg * 4.5, ys - 2
            d.line([q(cx, ys), q(xm, ym), q(xm + sg * 2.5, ym + 5)], fill=K, width=S)
        else:
            pts = [(x0 + sg * al * 0.85 * u, y0 - al * 0.8 * math.sin(u * 1.5)) for u in np.linspace(0, 1, 8)]
            d.line([q(*pt_) for pt_ in pts], fill=K, width=S)
    # head and its furniture
    ex = p.get("extra")
    if ex == "stag":
        for sg in (1, -1):
            pts = [(cx + sg * (2.5 + 7.5 * math.sin(u * 2.5)), top + 2 - 15 * u) for u in np.linspace(0, 1, 12)]
            d.line([q(*pt_) for pt_ in pts], fill=K, width=int(2.4 * S), joint="curve")
            d.line([q(*pts[6]), q(pts[6][0] - sg * 3.5, pts[6][1] - 1.5)], fill=K, width=int(1.6 * S))
    elif ex == "horn":
        d.polygon([q(cx - 2.2, top + 3), q(cx + 2.2, top + 3), q(cx + 0.6, top - 11), q(cx - 0.6, top - 11)], fill=K)
        d.line([q(cx - 3, top - 11), q(cx + 3, top - 11)], fill=K, width=int(1.5 * S))
    elif ex == "snout":
        sn = p.get("snout", 8)
        d.line([q(cx, top + 2), q(cx, top - sn)], fill=K, width=int(2.2 * S))
    elif ex == "jaws":
        for sg in (1, -1):
            d.line([q(cx + sg * 2.5, top + 1), q(cx + sg * 4, top - 4), q(cx + sg * 0.5, top - 6.5)], fill=K, width=int(1.3 * S))
    d.ellipse([q(cx - hw, top), q(cx + hw, top + hl + 3)], fill=K)
    d.polygon([q(*pt_) for pt_ in pro], fill=K)
    # elytra with a pattern clipped to them
    m = Image.new("L", tile.size, 0)
    ImageDraw.Draw(m).polygon([q(*pt_) for pt_ in ely], fill=255)
    pat = Image.new("RGB", tile.size, ink)
    pd = ImageDraw.Draw(pat)
    kind = p.get("pat", "black")
    lite = p.get("lite", P)
    if kind == "striae":
        for j in range(1, p.get("n", 4) + 1):
            fr = j / (p.get("n", 4) + 0.6)
            for sg in (1, -1):
                pts = [(cx + sg * ely_w(t) * fr, y_ely + 2 + t * (el - 4) * (1 - 0.10 * fr)) for t in ts]
                pd.line([q(*pt_) for pt_ in pts], fill=lite, width=S)
    elif kind == "stripes":
        pat.paste(lite, [0, 0, tile.size[0], tile.size[1]])
        n = p.get("n", 5)
        for j in range(n):
            fr = (j + 0.5) / n
            for sg in (1, -1):
                pts = [(cx + sg * ely_w(t) * fr, y_ely + t * el) for t in ts]
                pd.line([q(*pt_) for pt_ in pts], fill=ink, width=int(1.5 * S))
    elif kind == "spots":
        pat.paste(lite, [0, 0, tile.size[0], tile.size[1]])
        for (u, v, r) in p["spots"]:
            for sg in (1, -1):
                xx, yy = cx + sg * u * ew, y_ely + v * el
                pd.ellipse([q(xx - r, yy - r), q(xx + r, yy + r)], fill=ink)
    elif kind == "dots":           # light dots on dark
        for (u, v, r) in p["spots"]:
            for sg in (1, -1):
                xx, yy = cx + sg * u * ew, y_ely + v * el
                pd.ellipse([q(xx - r, yy - r), q(xx + r, yy + r)], fill=lite)
    elif kind == "bands":
        for (v0, v1, amp) in p["bands"]:
            up = [(cx + xx, y_ely + v0 * el + amp * math.sin(xx * 0.9)) for xx in np.linspace(-ew - 2, ew + 2, 30)]
            lo = [(cx + xx, y_ely + v1 * el + amp * math.sin(xx * 0.9 + 1)) for xx in np.linspace(ew + 2, -ew - 2, 30)]
            pd.polygon([q(*pt_) for pt_ in up + lo], fill=lite)
    elif kind == "pale":
        pat.paste(lite, [0, 0, tile.size[0], tile.size[1]])
        for _ in range(p.get("n", 30)):
            xx, yy = cx + rng.uniform(-ew, ew), y_ely + rng.uniform(0, el)
            pd.ellipse([q(xx - 0.5, yy - 0.5), q(xx + 0.5, yy + 0.5)], fill=K)
    tile.paste(pat, mask=m)
    d = ImageDraw.Draw(tile)
    d.line([q(*pt_) for pt_ in ely] + [q(*ely[0])], fill=K, width=int(1.3 * S))
    sut = K if kind in ("stripes", "spots", "pale") else P
    d.line([q(cx, y_ely + 1), q(cx, y_ely + el - 1)], fill=sut, width=S)
    d.line([q(cx - pro_w(1) + 1, y_ely), q(cx + pro_w(1) - 1, y_ely)], fill=P, width=S)     # pronotum / elytra seam
    d.line([q(cx - hw, top + hl + 0.5), q(cx + hw, top + hl + 0.5)], fill=P, width=S)       # neck
    if p.get("scut", True):
        d.polygon([q(cx - 1.6, y_ely + 0.5), q(cx + 1.6, y_ely + 0.5), q(cx, y_ely + 3.4)], fill=P if sut == P else K)


BEETLES = [
    dict(L=40, ew=11, pw=10, hw=5.5, extra="stag", ant="thread", al=6, pat="striae", n=2, pl=0.22),
    dict(L=46, ew=8, pw=6.5, hw=4, sh=0.72, ant="long", al=17, pat="bands", bands=[(0.18, 0.32, 1.5), (0.58, 0.70, 1.5)], ll=1.05),
    dict(L=38, ew=13.5, pw=10, hw=4.5, sh=0.95, pt=0.5, ant="fan", al=6, pat="black", ll=0.9, extra="horn"),
    dict(L=44, ew=10.5, pw=8.5, hw=4.5, sh=0.8, ant="thread", al=10, pat="stripes", n=5, extra="jaws"),
    dict(L=34, ew=7.5, pw=5, hw=3, sh=1.15, pl=0.2, ant="elbow", extra="snout", snout=10, pat="dots",
         spots=[(0.45, 0.2, 1.2), (0.5, 0.5, 1.3), (0.35, 0.78, 1.1)], ll=0.85),
    dict(L=48, ew=9.5, pw=8.5, hw=4.5, sh=0.78, t0=0.3, ant="thread", al=9, pat="striae", n=5),
    dict(L=42, ew=12.5, pw=9.5, hw=4.5, sh=0.9, ant="club", al=6, pat="spots",
         spots=[(0.5, 0.2, 2.6), (0.45, 0.55, 2.9), (0.3, 0.84, 2.0)], ll=0.95),
    dict(L=44, ew=7, pw=6, hw=3.5, sh=0.7, t0=0.3, pt=0.45, ant="long", al=20, pat="pale", n=26, ll=1.1),
    dict(L=28, ew=12.5, pw=9, hw=4, hl=0.12, pl=0.2, sh=0.92, pt=0.5, ant="club", al=4, pat="spots", lite=R,
         spots=[(0.42, 0.2, 2.2), (0.6, 0.5, 2.3), (0.25, 0.55, 1.8), (0.38, 0.82, 1.9)], ll=0.75, scut=False),
    dict(L=46, ew=12, pw=11.5, hw=6, sh=0.9, ant="fan", al=7, pat="striae", n=6, ll=1.0, pl=0.27),
    dict(L=40, ew=9, pw=7, hw=4.5, sh=0.75, ant="thread", al=12, pat="bands", bands=[(0.42, 0.56, 2.2)], extra="jaws", ll=1.15),
    dict(L=36, ew=13, pw=11, hw=4, sh=1.0, pt=0.45, pl=0.2, ant="club", al=4, pat="stripes", n=3, ll=0.8),
    dict(L=50, ew=9, pw=7, hw=4, sh=0.7, t0=0.32, pt=0.5, ant="thread", al=8, pat="black", ll=1.0),
    dict(L=42, ew=11, pw=8, hw=4.5, sh=0.85, ant="long", al=14, pat="dots",
         spots=[(0.5, 0.15, 1.6), (0.3, 0.35, 1.4), (0.6, 0.5, 1.7), (0.3, 0.68, 1.4), (0.4, 0.88, 1.2)]),
    dict(L=44, ew=12.5, pw=11, hw=5.5, sh=0.9, extra="horn", ant="fan", al=6, pat="striae", n=3, pl=0.26),
    dict(L=38, ew=8.5, pw=6, hw=3.5, sh=1.2, pl=0.2, ant="elbow", extra="snout", snout=13, pat="stripes", n=4, ll=0.9),
    dict(L=44, ew=10, pw=9, hw=5, sh=0.8, ant="thread", al=10, pat="spots",
         spots=[(0.5, 0.3, 3.4), (0.45, 0.72, 2.6)], extra="jaws"),
    dict(L=40, ew=11.5, pw=9, hw=5.5, extra="stag", ant="thread", al=5, pat="pale", n=18, pl=0.22),
]


def beetles():
    rng = np.random.default_rng(1964)
    S = 3
    img = Image.new("RGB", (W * S, H * S), P)
    cw, ch = 64, 84
    x0, y0 = 8, 6
    pins = []
    for i, p in enumerate(BEETLES):
        c, r = i % 6, i // 6
        cx = x0 + cw * c + cw / 2
        cy = y0 + ch * r + ch / 2 + (4 if p.get("extra") in ("stag", "horn", "snout") else 0)
        beetle(img, S, cx, cy, p, rng)
        L = p.get("L", 44)
        pins.append((cx + 3, cy - L / 2 + (p.get("hl", 0.14) + p.get("pl", 0.24)) * L + 6, p))
    img = snap(img.resize((W, H), Image.LANCZOS))
    d = draw1(img)
    for px, py, p in pins:                      # the collector's pin, through the right wing-case
        px, py = int(px), int(py)
        pass
    d.line([0, 262, W, 262], fill=K)
    fi = font("ital", 14)
    d.text((200, 274), "“…an inordinate fondness for beetles.”", font=fi, fill=K, anchor="mm")
    d.text((200, 290), "attributed to J. B. S. Haldane, d. 1 December 1964", font=font("mono", 10), fill=K, anchor="mm")
    save(img, 4)


# ---------------------------------------------------------------- 5. Day Without Art
def shroud():
    rng = np.random.default_rng(19891201)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    fx0, fx1, fy0, fy1 = 112, 288, 46, 236          # the picture frame
    a = np.full((H, W, 3), 255, np.uint8)
    img = Image.fromarray(a, "RGB")
    d = draw1(img)
    # nail and wire
    d.line([200, 20, 150, fy0], fill=K)
    d.line([200, 20, 250, fy0], fill=K)
    d.ellipse([197, 17, 203, 23], fill=K)
    # the frame and the painting — only a corner will show
    d.rectangle([fx0, fy0, fx1, fy1], fill=P, outline=K)
    d.rectangle([fx0 + 3, fy0 + 3, fx1 - 3, fy1 - 3], outline=K)
    d.rectangle([fx0 + 10, fy0 + 10, fx1 - 10, fy1 - 10], fill=R, outline=K)
    d.line([fx0, fy1, fx0 + 10, fy1 - 10], fill=K)
    # wall furniture
    d.line([0, 270, W, 270], fill=K)
    d.line([0, 273, W, 273], fill=K)
    d.rectangle([318, 150, 384, 196], outline=K)
    fm = font("monob", 10)
    for i, s in enumerate(("DAY", "WITHOUT", "ART")):
        d.text((324, 155 + i * 12), s, font=fm, fill=K)
    d.text((351, 207), "1 DEC 1989", font=font("mono", 10), fill=K, anchor="mm")
    a = np.asarray(img).copy()

    # the cloth
    t = (y - (fy0 - 6)) / 200.0
    flare = 1 + 0.07 * t
    xc = (x - 200) / flare
    half = 96 + 2.5 * np.sin(y / 15.0)
    hem = 247 + 5 * np.sin(x / 8.5) + 3 * np.sin(x / 21.0 + 1) - 46 * np.exp(-((x - 108) / 30.0) ** 2) * (x < 170)
    topy = fy0 - 6 + 5 * np.clip((np.abs(x - 200) - 80) / 16, 0, 1) ** 2
    cloth = (np.abs(xc) < half) & (y > topy) & (y < hem)
    # folds: a height field that fans out below the top edge, lit from the left
    drift = 0.9 + 0.5 * t
    h = np.zeros((H, W))
    for kx, amp, ph in ((0.085, 1.0, 0.3), (0.21, 0.55, 1.7), (0.37, 0.30, 4.0), (0.61, 0.16, 2.2)):
        h += amp * np.sin(kx * xc / drift * 1.25 + ph + 0.8 * np.sin(t * 2.2 + ph))
    # swags hanging between the two top corners
    for cxs, sgn in ((112, 1), (288, -1)):
        rr = np.hypot((x - cxs), (y - fy0) * 1.6)
        h += 0.5 * np.sin(rr / 9.0) * np.exp(-rr / 120.0)
    h *= np.clip(t * 5, 0.15, 1)                    # taut over the top rail
    gx = np.gradient(h, axis=1)
    gy = np.gradient(h, axis=0)
    lit = np.clip(-gx * 5.5 - gy * 2.0, 0, 1)
    tone = 0.035 + 0.62 * lit ** 1.25
    tone *= 0.85 + 0.3 * vnoise(rng, (H, W), (50, 40), 2)
    grain = rng.random((H, W)) < tone
    a[cloth] = 0
    a[cloth & grain] = 255
    # a hard edge to the cloth
    cm = Image.fromarray((cloth * 255).astype(np.uint8))
    edge = cloth & ~(np.asarray(cm.filter(ImageFilter.MinFilter(3))) > 0)
    a[edge] = 0
    # a soft shadow under the hem, on the wall only
    below = (~cloth) & (np.abs(x - 204) < 100) & (y >= hem) & (y < hem + 5) & ((x + y) % 2 == 0)
    wall = (a[:, :, 0] == 255) & (a[:, :, 1] == 255)
    a[below & wall & ~((x > fx0) & (x < fx1) & (y < fy1))] = 0
    save(Image.fromarray(a, "RGB"), 5)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "images"), exist_ok=True)
    breakthrough()
    taxicab()
    sixty()
    beetles()
    shroud()
    # contact sheet for checking by eye (not committed)
    sheet = Image.new("RGB", (W * 2 + 30, H * 3 + 40), (128, 128, 128))
    for i in range(5):
        im = Image.open(os.path.join(HERE, f"{i + 1}.png")).convert("RGB")
        sheet.paste(im, (10 + (i % 2) * (W + 10), 10 + (i // 2) * (H + 10)))
    out = os.environ.get("SHEET")
    if out:
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(out)
