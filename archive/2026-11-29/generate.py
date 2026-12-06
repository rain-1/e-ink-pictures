#!/usr/bin/env python3
"""2026-11-29 (Sun) — theme: drift.
Run from the repo root: python3 archive/2026-11-29/generate.py
Needs numpy + pillow. Writes images/1..5.png and archive/2026-11-29/1..5.png.

1 Doppler      (b. 29 Nov 1803)  wavefronts of a moving horn
2 Verwaschen   (29 Nov 1935)     Schroedinger's cat, fur going out of focus
3 Liv Glacier  (29 Nov 1929)     Byrd's Ford Trimotor from above, two bags falling
4 Marbled      (silent)          mathematical marbling: drops + comb, three inks
5 Hour by hour (tonight)         the Moon sliding towards Jupiter, 23h-07h, London
"""
import math, os, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 400, 300
K, WH, R = 0, 1, 2  # palette indices
OUT = "archive/2026-11-29"
F = "/usr/share/fonts/"
MONO = F + "truetype/dejavu/DejaVuSansMono.ttf"
MONOB = F + "truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANSB = F + "truetype/dejavu/DejaVuSans-Bold.ttf"
INTERB = F + "opentype/inter/Inter-Black.otf"
SERI = F + "truetype/liberation/LiberationSerif-Italic.ttf"
YY, XX = np.mgrid[0:H, 0:W].astype(float)


def font(p, s):
    return ImageFont.truetype(p, s)


def canvas(ground):
    im = Image.new("P", (W, H), ground)
    im.putpalette([0, 0, 0, 255, 255, 255, 255, 0, 0] + [0] * 759)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    return im, d


def from_array(a):
    im = Image.fromarray(a.astype(np.uint8), "P")
    im.putpalette([0, 0, 0, 255, 255, 255, 255, 0, 0] + [0] * 759)
    d = ImageDraw.Draw(im)
    d.fontmode = "1"
    return im, d


def save(im, n):
    a = np.asarray(im)
    assert a.shape == (H, W) and a.max() <= 2
    im.save(f"{OUT}/{n}.png")
    os.makedirs("images", exist_ok=True)
    shutil.copy(f"{OUT}/{n}.png", f"images/{n}.png")


def vnoise(rng, gw, gh, w=W, h=H):
    g = (rng.random((gh, gw)) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g, "L").resize((w, h), Image.BICUBIC)).astype(float) / 255


def mask3(draw_fn, thr=128):
    """Draw on a 3x L mask, block-mean down, threshold -> bool array."""
    m = Image.new("L", (W * 3, H * 3), 0)
    draw_fn(ImageDraw.Draw(m))
    a = np.asarray(m).astype(float).reshape(H, 3, W, 3).mean((1, 3))
    return a >= thr


# ---------------------------------------------------------------- 1 Doppler
def doppler():
    sx, sy = 268.0, 127.0          # the horn, now
    step, beta, n = 10.5, 0.62, 12  # wavefront spacing, v/c, fronts so far
    a = np.full((H, W), WH)
    for i in range(1, n + 1):
        r = step * i
        cx = sx - beta * r
        wdt = 2.6 - 2.0 * (i - 1) / (n - 1)       # young fronts are loud
        def ring(d, cx=cx, r=r, wdt=wdt):
            d.ellipse([3 * (cx - r) - wdt * 1.5, 3 * (sy - r) - wdt * 1.5,
                       3 * (cx + r) + wdt * 1.5, 3 * (sy + r) + wdt * 1.5], fill=255)
            d.ellipse([3 * (cx - r) + wdt * 1.5, 3 * (sy - r) + wdt * 1.5,
                       3 * (cx + r) - wdt * 1.5, 3 * (sy + r) - wdt * 1.5], fill=0)
        m = mask3(ring, 105)
        if i >= n - 2:                              # the oldest fronts are fading
            m &= ((XX + YY) % 2 == 0)
        a[m] = K
    im, d = from_array(a)
    # the track, and the horn
    for x in range(8, 392, 6):
        if abs(x - sx) > 9:
            d.line([x, sy, x + 2, sy], fill=K)
    d.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=WH)
    d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=R)
    d.polygon([(sx + 13, sy), (sx + 8, sy - 3), (sx + 8, sy + 3)], fill=R)
    f = font(MONO, 10)
    d.text((372, sy - 20), "♯", font=font(SANSB, 22), fill=K, anchor="mm")
    d.text((20, sy - 20), "♭", font=font(SANSB, 22), fill=K, anchor="mm")
    d.rectangle([370, sy - 2, 374, sy + 2], fill=K)
    d.rectangle([18, sy - 2, 22, sy + 2], fill=K)
    d.text((10, 262), "DOPPLER", font=font(INTERB, 22), fill=K)
    d.text((118, 263), "born Salzburg, 29 November 1803", font=f, fill=K)
    d.text((118, 275), "Utrecht 1845: horn players on a railway car,", font=f, fill=K)
    d.text((118, 286), "heard half a tone sharp, then half a tone flat", font=f, fill=K)
    return im


# ---------------------------------------------------------------- 2 the cat
def cat():
    rng = np.random.default_rng(1935)
    im, d = canvas(K)
    cx, cy = 186.0, 138.0
    A, B = 104.0, 74.0                 # body ellipse
    hx, hy, hr = 96.0, 190.0, 27.0     # head, resting at lower left, ears outward
    def inside_body(x, y):
        return ((x - cx) / A) ** 2 + ((y - cy) / B) ** 2 < 1
    def smear(x):                      # 0 at left, grows to the right ("verwaschen")
        return max(0.0, (x - 150) / 210.0) ** 1.6
    strokes = []
    # body: fur runs round the curl
    for _ in range(15000):
        x, y = cx + (rng.random() * 2 - 1) * A, cy + (rng.random() * 2 - 1) * B
        if not inside_body(x, y):
            continue
        u, v = (x - cx) / A, (y - cy) / B
        rr = math.hypot(u, v)
        th = math.atan2(v, u)
        lit = 0.55 - 0.45 * (u * 0.6 + v * 0.8)           # light from upper left
        tabby = 0.5 + 0.5 * math.sin(th * 9 + rr * 5.0)   # stripes across the back
        dens = lit * (0.35 + 0.65 * tabby) * (0.25 + 0.75 * rr ** 0.7)
        if rr > 0.9:
            dens *= 1.5
        if rr < 0.12:
            continue
        if math.hypot(x - hx, y - hy) < hr + 6:
            continue
        if rng.random() > dens:
            continue
        ang = math.atan2((y - cy) / B * A, (x - cx) / A * B) + math.pi / 2 + rng.normal(0, 0.22)
        strokes.append((x, y, ang, 4 + rng.random() * 5))
    # tail: a thick arc along the bottom, tip meeting the nose
    for _ in range(4200):
        t = rng.random()
        th = math.radians(-8 + 142 * t)
        w = 9 - 4 * t
        o = (rng.random() * 2 - 1)
        rx, ry = A + 14 + o * w, B + 14 + o * w
        x, y = cx + rx * math.cos(th), cy + ry * math.sin(th)
        ring = 0.5 + 0.5 * math.sin(t * 34)
        if math.hypot(x - hx, y - hy) < hr + 5:
            continue
        if rng.random() > (0.3 + 0.7 * ring) * (1 - 0.6 * abs(o)) * 0.9:
            continue
        ang = th + math.pi / 2 + rng.normal(0, 0.2)
        strokes.append((x, y, ang, 4 + rng.random() * 4))
    # head: fur runs back from the nose
    nx, ny = hx + 20, hy - 9
    for _ in range(3000):
        r0 = hr * math.sqrt(rng.random())
        t0 = rng.random() * 2 * math.pi
        x, y = hx + r0 * math.cos(t0), hy + r0 * math.sin(t0)
        dens = 0.22 + 0.78 * (r0 / hr) ** 2.5
        if rng.random() > dens * 0.8:
            continue
        ang = math.atan2(y - ny, x - nx) + rng.normal(0, 0.25)
        strokes.append((x, y, ang, 3 + rng.random() * 3))
    # ears
    for (ax, ay, bx, by, tx, ty) in [(72, 196, 80, 174, 54, 176), (79, 210, 99, 216, 80, 234)]:
        for _ in range(420):
            p, q = rng.random(), rng.random()
            if p + q > 1:
                p, q = 1 - p, 1 - q
            x = ax + p * (bx - ax) + q * (tx - ax)
            y = ay + p * (by - ay) + q * (ty - ay)
            if rng.random() > 0.35 + 0.65 * max(p, 1 - p - q, q):
                continue
            ang = math.atan2(ty - y, tx - x) + rng.normal(0, 0.2)
            strokes.append((x, y, ang, 3 + rng.random() * 2))
    for (x, y, ang, L) in strokes:
        s = smear(x)
        if s > 0:
            x += rng.normal(0, 26 * s)
            y += rng.normal(0, 26 * s)
            L *= max(0.0, 1 - 1.25 * s)
            if rng.random() < 0.45 * s:
                continue
        if L < 1.2:
            d.point((x, y), fill=WH)
        else:
            dx, dy = math.cos(ang) * L / 2, math.sin(ang) * L / 2
            d.line([x - dx, y - dy, x + dx, y + dy], fill=WH)
    # the box, in plan: dotted, corners solid
    x0, y0, x1, y1 = 24, 22, 376, 246
    for x in range(x0, x1 + 1, 4):
        d.point((x, y0), fill=WH); d.point((x, y1), fill=WH)
    for y in range(y0, y1 + 1, 4):
        d.point((x0, y), fill=WH); d.point((x1, y), fill=WH)
    for (px, py, sx_, sy_) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([px, py, px + 12 * sx_, py], fill=WH); d.line([px, py, px, py + 12 * sy_], fill=WH)
    # the flask: the one red thing
    fx, fy = 347, 50
    d.ellipse([fx - 11, fy - 9, fx + 11, fy + 13], fill=K)
    d.ellipse([fx - 8, fy - 6, fx + 8, fy + 10], fill=R)
    d.rectangle([fx - 3, fy - 16, fx + 3, fy - 5], fill=R)
    d.rectangle([fx - 5, fy - 18, fx + 5, fy - 16], fill=WH)
    f = font(MONO, 10)
    d.text((24, 256), "§5", font=font(MONOB, 12), fill=WH)
    d.text((48, 254), "Sind die Variablen wirklich verwaschen?", font=font(SERI, 15), fill=WH)
    d.text((24, 280), "E. Schrödinger, Naturwissenschaften 23 (48), 29 Nov 1935", font=f, fill=WH)
    return im


# ---------------------------------------------------------------- 3 Liv Glacier
def glacier():
    rng = np.random.default_rng(1929)
    xc = 190 + 62 * np.sin(YY / 92 + 0.5)
    hw = 96 + 26 * np.sin(YY / 58 + 2.2)
    s = (XX - xc) / hw
    ice = np.abs(s) < 1
    a = np.full((H, W), WH)
    n1 = vnoise(rng, 40, 60)
    n2 = vnoise(rng, 9, 7)
    # flow lines: 1 px streaks, broken up, thicker towards the margins
    N = 17
    ph = np.abs(((s * N + 0.5) % 1) - 0.5) * (hw / N)         # px from nearest line
    line = (ph < 0.55) & (n1 > 0.34)
    a[ice & line] = K
    # shear zone stipple at the margins
    edge = np.clip((np.abs(s) - 0.80) / 0.2, 0, 1)
    a[ice & (rng.random((H, W)) < edge ** 1.3 * 0.55)] = K
    # two icefalls: transverse crevasses, bowed downstream
    for (y0, half) in [(52, 24), (248, 20)]:
        t = YY - y0 - 22 * s ** 2
        zone = np.clip(1 - np.abs(t) / half, 0, 1)
        cre = (np.abs(((t + 3 * n2 * 8) % 6) - 3) < 0.8) & (n1 * 0.6 + n2 * 0.4 > 0.52 - 0.22 * zone) \
            & (zone > 0.05) & (np.abs(s) < 0.86)
        a[ice & cre] = K
        a[ice & np.roll(cre, 1, 0) & ~cre & (zone > 0.5)] = WH
    # medial moraine
    mor = (np.abs(s - 0.22 - 0.05 * np.sin(YY / 40)) < 0.035) & (rng.random((H, W)) < 0.5)
    a[ice & mor] = K
    # rock walls: black, with white contour scratches
    rock = ~ice
    a[rock] = K
    rn = vnoise(rng, 7, 6)
    gy, gx = np.gradient(rn)
    gm = np.hypot(gx, gy)
    for i, lv in enumerate(np.arange(0.15, 0.9, 0.075)):
        c = np.abs(rn - lv) < 0.55 * gm
        if i % 3:
            c &= ((XX + YY) % 2 == 0)
        a[rock & c] = WH
    a[rock & (np.abs(s) < 1.035)] = K
    im, d = from_array(a)

    # Ford Trimotor in plan (units: px at 1x, nose towards -y), then rotate
    px, py, rot = 236.0, 142.0, math.radians(-17)
    def T(u, v, ox=0.0, oy=0.0):
        return (3 * (px + ox + u * math.cos(rot) - v * math.sin(rot)),
                3 * (py + oy + u * math.sin(rot) + v * math.cos(rot)))
    def plane(d3, ox=0.0, oy=0.0, grow=0.0):
        g = grow
        P = lambda pts: d3.polygon([T(u, v, ox, oy) for (u, v) in pts], fill=255)
        P([(-4.5 - g, -26), (4.5 + g, -26), (5 + g, -6), (3 + g, 38 + g), (-3 - g, 38 + g), (-5 - g, -6)])   # fuselage
        P([(-3 - g, -33 - g), (3 + g, -33 - g), (4.5 + g, -26), (-4.5 - g, -26)])                           # nose engine
        P([(-57 - g, -14), (-50, -19 - g), (50, -19 - g), (57 + g, -14), (55 + g, -5), (40, -1 + g),
           (-40, -1 + g), (-55 - g, -5)])                                                                   # wing
        for e in (-21, 21):
            P([(e - 3 - g, -26 - g), (e + 3 + g, -26 - g), (e + 3.5 + g, -17), (e - 3.5 - g, -17)])         # wing engines
        P([(-17 - g, 30), (-14, 26 - g), (14, 26 - g), (17 + g, 30), (15 + g, 36 + g), (-15 - g, 36 + g)])  # tailplane
    sh = mask3(lambda d3: plane(d3, 34, 40))
    arr = np.asarray(im).copy()
    halo = np.asarray(Image.fromarray((mask3(lambda d3: plane(d3)) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 0
    arr[halo & ice] = WH
    arr[sh & ((XX + YY) % 2 == 0)] = K
    arr[sh & ((XX + YY) % 2 == 1) & ice] = WH
    outl = mask3(lambda d3: plane(d3, grow=1.6))
    body = mask3(lambda d3: plane(d3))
    arr[outl] = K
    arr[body] = WH
    # corrugated skin: fine lines along the chord of the wing
    def corr(d3):
        for u in np.arange(-52, 53, 3.0):
            if abs(u) < 6:
                continue
            d3.line([T(u, -16), T(u, -4)], fill=255, width=2)
        d3.line([T(0, -22), T(0, 34)], fill=255, width=2)
        for e in (-21, 0, 21):
            v0 = -27 if e else -34
            d3.line([T(e - 9, v0), T(e + 9, v0)], fill=255, width=3)   # propeller discs
    arr[mask3(corr, 90) & (body | outl)] = K
    im, d = from_array(arr)
    # two bags, out of the trap door
    for (u, v) in [(4, 62), (9, 92)]:
        bx, by = T(u, v)
        bx, by = bx / 3, by / 3
        d.rectangle([bx - 5, by - 5, bx + 5, by + 5], fill=WH)
        d.rectangle([bx - 3, by - 3, bx + 3, by + 3], fill=R)
    for v in range(44, 86, 5):
        if 56 < v < 68:
            continue
        qx, qy = T(2 + (v - 44) * 0.14, v)
        d.point((qx / 3, qy / 3), fill=K)
    f = font(MONO, 10)
    d.rectangle([0, 256, 164, 299], fill=K)
    d.text((8, 260), "LIV GLACIER", font=font(SANSB, 12), fill=WH)
    d.text((8, 274), "29 NOV 1929 · to the Pole", font=f, fill=WH)
    d.text((8, 285), "food overboard, to climb", font=f, fill=WH)
    return im


# ---------------------------------------------------------------- 4 marbling
def marble():
    rng = np.random.default_rng(29)
    ops = []
    # drops: concentric "stones" along a loose row, then scattered small ones
    seq = [K, WH, R, WH, K, WH]
    for c in range(7):
        cxx = 30 + c * 57 + rng.normal(0, 6)
        cyy = 150 + rng.normal(0, 34)
        for j in range(9):
            col = seq[(j + c) % len(seq)]
            ops.append(("drop", cxx + rng.normal(0, 2), cyy + rng.normal(0, 2), 30 - j * 1.6, col))
    for _ in range(46):
        ops.append(("drop", rng.random() * W, rng.random() * H, 5 + rng.random() * 9,
                    [K, WH, WH, R][rng.integers(4)]))
    # comb: tines drawn vertically, alternately up and down (gel-git) ...
    for i, x in enumerate(np.arange(10, W, 38.0)):
        ops.append(("tine", x, 0.0, 0.0, 1.0 if i % 2 else -1.0, 58.0, 11.0))
    # ... then one long wavy stroke of a single stylus across
    for y, sg in [(86, 1.0), (214, -1.0)]:
        ops.append(("tine", 0.0, float(y), sg, 0.0, 46.0, 16.0))

    S = 2
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(float)
    x = (xx + 0.5) / S
    y = (yy + 0.5) / S
    out = np.full(x.shape, -1)
    for op in reversed(ops):
        if op[0] == "tine":
            _, ax, ay, mx, my, z, lam = op
            dist = np.abs((x - ax) * my - (y - ay) * mx)       # distance from the tine's line
            sh = z * lam / (dist + lam)
            x = x - mx * sh
            y = y - my * sh
        else:
            _, cx, cy, r, col = op
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            ins = (d2 < r * r) & (out < 0)
            out[ins] = col
            k = np.sqrt(np.clip(1 - r * r / np.maximum(d2, 1e-9), 0, 1))
            x = np.where(d2 >= r * r, cx + dx * k, x)
            y = np.where(d2 >= r * r, cy + dy * k, y)
    # the bath itself: fine black veining on white
    vein = (np.abs(((x * 0.9 + 7 * np.sin(y / 23)) % 15) - 7.5) < 2.0)
    out = np.where(out < 0, np.where(vein, K, WH), out)
    # 2x -> 1x by majority of the four samples
    b = out.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, 4)
    cnt = np.stack([(b == c).sum(-1) for c in (K, WH, R)], -1)
    a = cnt.argmax(-1)
    im, d = from_array(a)
    return im


# ---------------------------------------------------------------- 5 hour by hour
def moon():
    # PyEphem, topocentric from London (51.5 N, 0.1 W), equinox of date, 29-30 Nov 2026
    hours = ["23", "00", "01", "02", "03", "04", "05", "06", "07"]
    mpos = [(144.305, 13.906), (144.838, 13.706), (145.330, 13.502), (145.785, 13.291), (146.208, 13.073),
            (146.608, 12.845), (146.994, 12.607), (147.377, 12.360), (147.766, 12.104)]
    jup, mars, reg = (149.257, 13.346), (154.47, 13.035), (152.454, 11.834)
    k_lit = 0.607
    # a few field stars (J2000 + precession to date: +0.36, -0.13), mag
    stars = [(151.83, 16.76, 3.5), (145.29, 9.89, 3.5), (158.20, 9.31, 3.9), (151.98, 10.00, 4.4),
             (149.56, 12.44, 5.3), (152.65, 15.0, 5.5), (147.0, 15.6, 5.6), (156.3, 14.1, 5.4),
             (143.6, 11.3, 5.3), (155.9, 16.9, 5.6), (148.2, 9.2, 5.8), (157.4, 12.0, 5.7)]
    stars = [(a + 0.36, b - 0.13, m) for a, b, m in stars]
    sc, a0, d0, cyy = 31.0, 149.45, 12.9, 132.0
    def P(al, de):
        return (W / 2 - (al - a0) * math.cos(math.radians(de)) * sc, cyy - (de - d0) * sc)
    im, d = canvas(K)
    rng = np.random.default_rng(30)
    for _ in range(70):                                   # faint dust, kept clear of the band of action
        x, y = rng.integers(0, W), rng.integers(0, 232)
        if abs(y - cyy) > 58:
            d.point((x, y), fill=WH)
    for (al, de, m) in stars:
        x, y = P(al, de)
        if m < 4:
            d.rectangle([x - 1, y - 1, x + 1, y + 1], fill=WH)
        elif m < 5:
            d.rectangle([x, y, x + 1, y + 1], fill=WH)
        else:
            d.point((x, y), fill=WH)
    rm = 0.5425 / 2 * sc
    # earlier Moons as dotted rings
    for i, (al, de) in enumerate(mpos[:-1]):
        x, y = P(al, de)
        nd = 22
        for q in range(nd):
            t = 2 * math.pi * q / nd
            d.point((x + rm * math.cos(t), y + rm * math.sin(t)), fill=WH)
    # the last Moon, lit: waning gibbous, bright limb to the east (left)
    x, y = P(*mpos[-1])
    def lit(d3):
        for yy_ in range(int(3 * (y - rm) - 3), int(3 * (y + rm) + 4)):
            for xx_ in range(int(3 * (x - rm) - 3), int(3 * (x + rm) + 4)):
                u, v = (xx_ + 0.5) / 3 - x, (yy_ + 0.5) / 3 - y
                # rotate so u' points east along the path
                ex, ey = -math.cos(tilt), math.sin(tilt)
                up = u * ex + v * ey
                vp = -u * ey + v * ex
                if up * up + vp * vp <= rm * rm:
                    lim = math.sqrt(max(rm * rm - vp * vp, 0))
                    if up > -(2 * k_lit - 1) * lim:
                        d3.point((xx_, yy_), fill=255)
    x7, y7 = P(*mpos[-1]); x0_, y0_ = P(*mpos[0])
    tilt = math.atan2(y7 - y0_, -(x7 - x0_))               # slope of the path on the chart
    d.ellipse([x - rm - 2, y - rm - 2, x + rm + 2, y + rm + 2], fill=K)
    m = mask3(lit)
    arr = np.asarray(im).copy()
    arr[m] = WH
    im, d = from_array(arr)
    for q in range(26):
        t = 2 * math.pi * q / 26
        d.point((x + rm * math.cos(t), y + rm * math.sin(t)), fill=WH)
    f = font(MONO, 10)
    # hour ticks under the chain
    for i, (al, de) in enumerate(mpos):
        xx_, yy_ = P(al, de)
        if i % 2 == 0:
            d.text((xx_, yy_ + rm + 9), hours[i] + "h", font=f, fill=WH, anchor="mm")
    # Jupiter
    jx, jy = P(*jup)
    d.ellipse([jx - 3, jy - 3, jx + 3, jy + 3], fill=WH)
    for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        d.line([jx + dx * 6, jy + dy * 6, jx + dx * 9, jy + dy * 9], fill=WH)
    d.text((jx, jy - 20), "JUPITER", font=f, fill=WH, anchor="mm")
    # Mars: the red thing
    mx_, my_ = P(*mars)
    d.ellipse([mx_ - 3, my_ - 3, mx_ + 3, my_ + 3], fill=R)
    d.text((mx_, my_ - 14), "MARS", font=f, fill=WH, anchor="mm")
    # Regulus
    rx, ry = P(*reg)
    d.rectangle([rx - 1, ry - 1, rx + 1, ry + 1], fill=WH)
    d.point((rx - 3, ry), fill=WH); d.point((rx + 3, ry), fill=WH)
    d.point((rx, ry - 3), fill=WH); d.point((rx, ry + 3), fill=WH)
    d.text((rx, ry + 14), "REGULUS", font=f, fill=WH, anchor="mm")
    # scale: one degree
    d.line([330, 222, 330 + sc, 222], fill=WH)
    d.line([330, 219, 330, 225], fill=WH); d.line([330 + sc, 219, 330 + sc, 225], fill=WH)
    d.text((330 + sc / 2, 232), "1°", font=f, fill=WH, anchor="mm")
    d.text((12, 246), "HOUR BY HOUR", font=font(INTERB, 26), fill=WH)
    d.text((13, 279), "the Moon closing on Jupiter · 29-30 Nov 2026 · from London", font=f, fill=WH)
    d.text((12, 12), "E", font=f, fill=WH); d.text((382, 12), "W", font=f, fill=WH)
    return im


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, fn in enumerate([doppler, cat, glacier, marble, moon], 1):
        save(fn(), n)
    sheet = Image.new("RGB", (W * 2 + 30, H * 3 + 40), (120, 120, 120))
    for n in range(5):
        sheet.paste(Image.open(f"{OUT}/{n + 1}.png").convert("RGB"), (10 + (n % 2) * (W + 10), 10 + (n // 2) * (H + 10)))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.environ.get("SHEET", "/tmp/sheet.png"))
