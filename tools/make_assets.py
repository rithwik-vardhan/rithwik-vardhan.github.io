#!/usr/bin/env python3
"""Generates the site's original SVG artwork (patterns, favicon, thumbnails).

Run from the project root:  python3 tools/make_assets.py
Everything here is abstract/illustrative (no real data) -- swap the generated
thumbnails for your real figures whenever you have them (see README.md).
"""
import math
import os
import numpy as np
from scipy.spatial import Voronoi

OUT = os.path.join(os.path.dirname(__file__), "..")
rng = np.random.default_rng(42)

INK = "#1b2c31"      # dark teal (site base colour)
BLUE = "#25537d"
TEAL = "#2aa198"
SAND = "#e9eef4"
TERRA = "#93401e"
AMBER = "#e0a73a"
GREEN = "#48712c"
RED = "#c8553d"
SKY = "#4f9ad6"


def save(path, svg):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(svg)


def svg(w, h, body, bg=None, defs=""):
    bgrect = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice">'
            f'<defs>{defs}</defs>{bgrect}{body}</svg>')


def smooth_field(nx, ny, scale=6, seed=0):
    r = np.random.default_rng(seed)
    f = np.zeros((ny, nx))
    xs = np.linspace(0, 1, nx)[None, :]
    ys = np.linspace(0, 1, ny)[:, None]
    for _ in range(9):
        kx, ky = r.uniform(0.5, scale, 2)
        px, py = r.uniform(0, 2 * math.pi, 2)
        a = r.uniform(0.4, 1.0) / (0.5 + 0.5 * math.hypot(kx, ky))
        f += a * np.sin(2 * math.pi * kx * xs + px) * np.cos(2 * math.pi * ky * ys + py)
    return f


# ---------------------------------------------------------------- contour lines
def contour_paths(w, h, levels=18, seed=3, stroke="#fff", opacity=0.12, sw=1.2):
    """Marching-squares contours of a smooth random field -> SVG paths."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    nx, ny = 90, int(90 * h / w)
    f = smooth_field(nx, ny, scale=4.5, seed=seed)
    X, Y = np.meshgrid(np.linspace(0, w, nx), np.linspace(0, h, ny))
    fig, ax = plt.subplots()
    cs = ax.contour(X, Y, f, levels=levels)
    paths = []
    for segs in cs.allsegs:
        for seg in segs:
            if len(seg) < 4:
                continue
            d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in seg)
            paths.append(f'<path d="{d}"/>')
    plt.close(fig)
    return (f'<g fill="none" stroke="{stroke}" stroke-opacity="{opacity}" '
            f'stroke-width="{sw}" stroke-linejoin="round">{"".join(paths)}</g>')


save("assets/bg-contour.svg", svg(1200, 700, contour_paths(1200, 700, 22, 7)))
save("assets/bg-contour-dark.svg", svg(1200, 700, contour_paths(1200, 700, 22, 11, stroke="#1b2c31", opacity=0.10)))


# ---------------------------------------------------------------- wave horizon
def wave_layer(w, h, base, amp, freq, phase, fill, opacity):
    pts = []
    for x in range(0, w + 10, 10):
        y = base + amp * math.sin(freq * x + phase) + 0.45 * amp * math.sin(2.3 * freq * x + 1.7 * phase)
        pts.append(f"{x},{y:.1f}")
    d = "M0," + str(h) + " L" + " L".join(pts) + f" L{w},{h} Z"
    return f'<path d="{d}" fill="{fill}" fill-opacity="{opacity}"/>'


waves = "".join(
    wave_layer(1200, 400, 250 + 38 * i, 16 + 4 * i, 0.006 + 0.0011 * i, 1.3 * i, "#ffffff", 0.07 + 0.035 * i)
    for i in range(5)
)
# a few falling rain streaks
rain = "".join(
    f'<line x1="{x}" y1="{y}" x2="{x - 6}" y2="{y + 22}" stroke="#fff" stroke-opacity="0.16" stroke-width="1.6" stroke-linecap="round"/>'
    for x, y in zip(rng.uniform(0, 1200, 46), rng.uniform(0, 210, 46))
)
save("assets/bg-waves.svg", svg(1200, 400, rain + waves))


# ---------------------------------------------------------------- favicon / logo
favicon = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="{INK}"/>
<path d="M32 9 C32 9 15 28 15 39 a17 17 0 0 0 34 0 C49 28 32 9 32 9 Z" fill="{SKY}"/>
<path d="M32 27 l3.2 6.9 7.6 .9 -5.6 5.2 1.5 7.5 -6.7 -3.8 -6.7 3.8 1.5 -7.5 -5.6 -5.2 7.6 -.9 Z" fill="#fff"/>
</svg>'''
save("assets/favicon.svg", favicon)


# ---------------------------------------------------------------- thumbnail motifs
W, H = 800, 480


def frame(body, bg=INK, extra_defs=""):
    contour = contour_paths(W, H, 12, seed=int(rng.integers(1, 999)), opacity=0.07)
    return svg(W, H, contour + body, bg=bg, defs=extra_defs)


def diverging(v):
    """v in [-1, 1] -> blue..white..red-ish hex."""
    v = max(-1, min(1, v))
    if v < 0:
        t = -v
        r, g, b = 255 - int(t * (255 - 37)), 255 - int(t * (255 - 83)), 255 - int(t * (255 - 125))
    else:
        t = v
        r, g, b = 255 - int(t * (255 - 200)), 255 - int(t * (255 - 85)), 255 - int(t * (255 - 61))
    return f"#{r:02x}{g:02x}{b:02x}"


def enso_bars(seed=1, n=46, x0=50, x1=750, mid=260, scale=150, cl=None):
    r = np.random.default_rng(seed)
    v = np.cumsum(r.normal(0, 0.5, n))
    v = (v - v.mean())
    v = np.convolve(v, np.ones(3) / 3, mode="same")
    v = v / np.abs(v).max()
    bw = (x1 - x0) / n
    bars = []
    for i, val in enumerate(v):
        h = abs(val) * scale
        y = mid - h if val >= 0 else mid
        col = RED if val >= 0 else SKY
        bars.append(f'<rect x="{x0 + i * bw + 1:.1f}" y="{y:.1f}" width="{bw - 2:.1f}" height="{h:.1f}" fill="{col}" rx="1.5"/>')
    axis = f'<line x1="{x0}" y1="{mid}" x2="{x1}" y2="{mid}" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>'
    return axis + "".join(bars)


def thumb_enso():
    body = enso_bars(5, 46, 50, 750, 190, 120)
    body += enso_bars(9, 46, 50, 750, 390, 70).replace(RED, AMBER).replace(SKY, TEAL)
    return frame(body)


def thumb_stipple_map():
    r = np.random.default_rng(4)
    cells = []
    nx, ny = 34, 19
    f = smooth_field(nx, ny, 2.2, seed=12)
    f = (f - f.min()) / (f.max() - f.min())
    for j in range(ny):
        for i in range(nx):
            # irregular outline (a vaguely state-shaped blob)
            u, v = (i / nx - 0.5), (j / ny - 0.5)
            if (u / 0.46) ** 2 + (v / 0.44) ** 2 + 0.12 * math.sin(7 * u + 2 * v) > 1:
                continue
            x, y = 55 + i * 20.5, 35 + j * 22
            val = f[j, i]
            col = diverging((val - 0.5) * 2.2)
            cells.append(f'<rect x="{x - 9:.1f}" y="{y - 9:.1f}" width="18" height="18" rx="3" fill="{col}" fill-opacity=".92"/>')
            if abs(val - 0.5) > 0.22:  # significance stippling
                cells.append(f'<circle cx="{x}" cy="{y}" r="2.6" fill="#1b2c31"/>')
    return frame("".join(cells))


def voronoi_cells(npts, seed, w=W, h=H, pad=40):
    r = np.random.default_rng(seed)
    pts = np.column_stack([r.uniform(pad, w - pad, npts), r.uniform(pad, h - pad, npts)])
    far = np.array([[-w, -h], [3 * w, -h], [-w, 3 * h], [3 * w, 3 * h]])
    vor = Voronoi(np.vstack([pts, far]))
    polys = []
    for i in range(npts):
        reg = vor.regions[vor.point_region[i]]
        if -1 in reg or not reg:
            continue
        polys.append([vor.vertices[k] for k in reg])
    return pts, polys


def clip_poly(poly, w=W, h=H, pad=30):
    pts = [(min(max(x, pad), w - pad), min(max(y, pad), h - pad)) for x, y in poly]
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def thumb_thiessen():
    pts, polys = voronoi_cells(45, 8)
    r = np.random.default_rng(2)
    body = []
    for poly in polys:
        t = r.uniform(0, 1)
        col = AMBER if t < 0.3 else (TERRA if t < 0.55 else (SKY if t > 0.85 else "#3b6e8f"))
        body.append(f'<polygon points="{clip_poly(poly)}" fill="{col}" fill-opacity=".78" stroke="#fff" stroke-opacity=".7" stroke-width="1.6"/>')
    body += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#fff"/>' for x, y in pts if 30 < x < W - 30 and 30 < y < H - 30]
    return frame("".join(body))


def thumb_districts():
    pts, polys = voronoi_cells(24, 21)
    r = np.random.default_rng(6)
    body = []
    palette = [(TEAL, 0.5), (AMBER, 0.25), (RED, 0.15), ("#2b4249", 0.10)]
    for poly in polys:
        t = r.uniform(0, 1)
        acc = 0
        col = "#2b4249"
        for c, p in palette:
            acc += p
            if t < acc:
                col = c
                break
        body.append(f'<polygon points="{clip_poly(poly)}" fill="{col}" fill-opacity=".85" stroke="#f7f5f3" stroke-width="3" stroke-linejoin="round"/>')
    # legend chips
    for k, (c, _) in enumerate(palette):
        body.append(f'<rect x="{60 + k * 34}" y="425" width="24" height="14" rx="3" fill="{c}"/>')
    return frame("".join(body))


def thumb_kde():
    xs = np.linspace(0, 1, 160)

    def curve(mu, sd, amp):
        return amp * np.exp(-((xs - mu) ** 2) / (2 * sd ** 2))

    body = []
    for mu, sd, amp, col in [(0.38, 0.11, 250, SKY), (0.50, 0.12, 215, "#e8e8e8"), (0.64, 0.10, 270, RED)]:
        y = 400 - curve(mu, sd, amp)
        pts = " ".join(f"{60 + x * 680:.1f},{yy:.1f}" for x, yy in zip(xs, y))
        body.append(f'<polygon points="60,400 {pts} 740,400" fill="{col}" fill-opacity=".38"/>')
        body.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="4" stroke-linejoin="round"/>')
    body.append('<line x1="60" y1="400" x2="740" y2="400" stroke="#fff" stroke-opacity=".6" stroke-width="2"/>')
    return frame("".join(body))


def thumb_heat():
    r = np.random.default_rng(14)
    rows, cols = 7, 12
    body = []
    f = smooth_field(cols, rows, 1.6, seed=3)
    f = f / np.abs(f).max()
    for j in range(rows):
        for i in range(cols):
            val = f[j, i] + r.normal(0, 0.15)
            body.append(f'<rect x="{70 + i * 55}" y="{50 + j * 52}" width="50" height="47" rx="5" fill="{diverging(val)}"/>')
            if abs(val) > 0.55:
                body.append(f'<text x="{70 + i * 55 + 25}" y="{50 + j * 52 + 31}" text-anchor="middle" font-family="sans-serif" font-size="20" font-weight="700" fill="#1b2c31">*</text>')
    return frame("".join(body))


def hsv_hex(h, s=0.85, v=0.95):
    import colorsys
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


def thumb_sar():
    """Interferogram-style phase fringes (purely decorative)."""
    nx, ny = 48, 29
    cw, ch = 15.2, 15.2
    f = smooth_field(nx, ny, 2.0, seed=5) * 5.0
    xs = np.linspace(-1, 1, nx)[None, :]
    ys = np.linspace(-1, 1, ny)[:, None]
    phase = f + 3.2 * np.hypot(xs * 1.4, ys)
    body = []
    for j in range(ny):
        for i in range(nx):
            body.append(f'<rect x="{35 + i * cw:.1f}" y="{22 + j * ch:.1f}" width="{cw + .4:.1f}" height="{ch + .4:.1f}" fill="{hsv_hex(phase[j, i] / (2 * math.pi), .5, .88)}"/>')
    return frame("".join(body))


def thumb_document():
    lines = "".join(f'<rect x="270" y="{150 + k * 28}" width="{240 - (k % 3) * 40}" height="9" rx="4" fill="#1b2c31" fill-opacity=".28"/>' for k in range(8))
    body = f'''<g transform="rotate(-4 400 240)">
      <rect x="230" y="50" width="340" height="390" rx="10" fill="#f7f5f3" stroke="#fff" stroke-width="2"/>
      <rect x="270" y="85" width="260" height="16" rx="5" fill="{BLUE}"/>
      <rect x="270" y="112" width="170" height="10" rx="5" fill="{BLUE}" fill-opacity=".6"/>
      {lines}
      <rect x="270" y="388" width="120" height="30" rx="6" fill="{TEAL}"/>
    </g>'''
    return frame(body)


def thumb_utube():
    """Stylised U-tube manometer for the fluid-mechanics tutorial set."""
    body = f'''
    <g stroke="#fff" stroke-width="10" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".85">
      <path d="M270 60 V300 a130 130 0 0 0 260 0 V60"/>
    </g>
    <path d="M270 190 V300 a130 130 0 0 0 260 0 V130 H530 V300 a130 130 0 0 1 -260 0 Z" fill="none"/>
    <path d="M275 190 H525 V300 a125 125 0 0 1 -250 0 Z" fill="{SKY}" fill-opacity=".0"/>
    <path d="M275 200 V300 a125 125 0 0 0 250 0 V135 H275 Z" fill="{SKY}" fill-opacity=".55"/>
    <rect x="270" y="135" width="260" height="0" />
    <path d="M275 200 H400" stroke="#fff" stroke-dasharray="8 8" stroke-opacity=".7" stroke-width="3"/>
    <path d="M400 135 H525" stroke="#fff" stroke-dasharray="8 8" stroke-opacity=".7" stroke-width="3"/>
    <g stroke="{AMBER}" stroke-width="5" stroke-linecap="round"><path d="M610 135 V200"/><path d="M598 146 L610 134 L622 146"/><path d="M598 189 L610 201 L622 189"/></g>
    <text x="640" y="176" font-family="sans-serif" font-size="30" font-weight="700" fill="{AMBER}">h</text>
    '''
    return frame(body)


def thumb_model_flow():
    def box(x, y, w, h, label, col):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{col}" fill-opacity=".9"/>'
                f'<text x="{x + w / 2}" y="{y + h / 2 + 9}" text-anchor="middle" font-family="sans-serif" font-size="25" font-weight="700" fill="#fff">{label}</text>')
    arrow = lambda x1, y1, x2, y2: (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#fff" stroke-width="4" stroke-opacity=".8"/>'
                                    f'<polygon points="{x2},{y2} {x2 - 14},{y2 - 9} {x2 - 14},{y2 + 9}" fill="#fff" fill-opacity=".8"/>')
    body = (box(40, 190, 150, 100, "Diagnose", BLUE) + arrow(190, 240, 255, 240)
            + box(255, 190, 150, 100, "Simulate", TEAL) + arrow(405, 240, 470, 240)
            + box(470, 190, 150, 100, "Attribute", TERRA) + arrow(620, 240, 685, 240)
            + f'<circle cx="725" cy="240" r="38" fill="{AMBER}"/>'
            + '<text x="725" y="250" text-anchor="middle" font-family="sans-serif" font-size="28" font-weight="700" fill="#1b2c31">?</text>')
    return frame(body)


def thumb_whiplash():
    """Dry -> wet swing: a drought-to-flood index line crossing the zero line."""
    xs = np.linspace(0, 1, 120)
    y = 0.9 * np.sin(2 * math.pi * 1.6 * xs + 0.6) * (0.55 + 0.45 * np.sin(2 * math.pi * 0.6 * xs + 1))
    mid, sc = 245, 150
    pts = [(55 + x * 690, mid - v * sc) for x, v in zip(xs, y)]
    up = " ".join(f"{a:.1f},{min(b, mid):.1f}" for a, b in pts)
    dn = " ".join(f"{a:.1f},{max(b, mid):.1f}" for a, b in pts)
    body = (f'<polygon points="55,{mid} {up} 745,{mid}" fill="{SKY}" fill-opacity=".55"/>'
            f'<polygon points="55,{mid} {dn} 745,{mid}" fill="{AMBER}" fill-opacity=".6"/>'
            f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in pts)}" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round"/>'
            f'<line x1="55" y1="{mid}" x2="745" y2="{mid}" stroke="#fff" stroke-opacity=".7" stroke-width="2"/>')
    return frame(body)


thumbs = {
    "thumb-enso-iod-maps": thumb_stipple_map(),
    "thumb-whiplash-maps": thumb_thiessen(),
    "thumb-flood-validation": thumb_districts(),
    "thumb-sar-composites": thumb_sar(),
    "thumb-enso-series": thumb_enso(),
    "thumb-kde": thumb_kde(),
    "thumb-meanshift-heatmap": thumb_heat(),
    "thumb-conference-paper": thumb_document(),
    "thumb-fluid-tutorials": thumb_utube(),
    # research-card images
    "img-research-enso": thumb_enso(),
    "img-research-whiplash": thumb_whiplash(),
    "img-research-sar": thumb_sar(),
    "img-research-validation": thumb_districts(),
    "img-research-modelling": thumb_model_flow(),
}
for name, s in thumbs.items():
    folder = "assets/research" if name.startswith("img-research") else "assets/thumbs"
    save(f"{folder}/{name}.svg", s)


# ---------------------------------------------------------------- resource category tiles
def tile(glyph, c1, c2):
    defs = (f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient>')
    body = (f'<rect width="{W}" height="{H}" fill="url(#g)"/>'
            + contour_paths(W, H, 16, seed=int(rng.integers(1, 999)), opacity=0.12)
            + f'<g fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" transform="translate(400 240)">{glyph}</g>')
    return svg(W, H, body, defs=defs)


glyphs = {
    "ebook": ('<path d="M-130 -90 H-10 V100 H-130 Z M10 -90 H130 V100 H10 Z" />'
              '<path d="M-90 -50 H-50 M-90 -15 H-50 M50 -50 H90 M50 -15 H90" stroke-width="9"/>', BLUE, INK),
    "dataset": ('<ellipse cx="0" cy="-70" rx="110" ry="36"/><path d="M-110 -70 V70 a110 36 0 0 0 220 0 V-70"/>'
                '<path d="M-110 0 a110 36 0 0 0 220 0"/>', TEAL, INK),
    "tool": ('<circle cx="0" cy="0" r="46"/><path d="M0 -118 V-70 M0 70 V118 M-118 0 H-70 M70 0 H118 M-84 -84 L-52 -52 M52 52 L84 84 M84 -84 L52 -52 M-52 52 L-84 84"/>', TERRA, INK),
    "tutorial": ('<rect x="-135" y="-95" width="270" height="190" rx="20"/><path d="M-30 -45 L60 0 L-30 45 Z" fill="#fff"/>', GREEN, INK),
    "website": ('<circle cx="0" cy="0" r="105"/><ellipse cx="0" cy="0" rx="45" ry="105"/><path d="M-105 0 H105 M-90 -50 H90 M-90 50 H90"/>', "#3b6e8f", INK),
}
for k, (g, c1, c2) in glyphs.items():
    save(f"assets/resources/tile-{k}.svg", tile(g, c1, c2))

print("assets written")
