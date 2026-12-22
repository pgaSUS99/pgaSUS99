#!/usr/bin/env python3
"""Draws the ink banners and timeline, and rewrites the generated parts of README.md.

    python gen.py

Add a CVE to cves.json, run this, commit. Stdlib only, no network. Deterministic: the
brush is seeded with 1645, the year Musashi wrote the Dokkōdō, so the same
input always produces the same bytes.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import random
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
SEED = 1645

PALETTES = {
    # Vagabond: sumi ink on washi, one vermilion seal.
    "light": dict(paper="#efe8da", ink="#1c1916", ink2="#4b453c", ink3="#776f62",
                  red="#a8281f", enso="#1c1916", speck="#3a3128", speck_op=0.10),
    # Berserk: the eclipse. Same stroke, now a ring of blood around a black sun.
    "dark": dict(paper="#0f0e0d", ink="#e8e1d3", ink2="#b9b1a2", ink3="#8a8274",
                 red="#c8392e", enso="#c8392e", speck="#f1e6d0", speck_op=0.05),
}

SERIF = ('"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,'
         '"Yu Mincho","YuMincho","Hiragino Mincho ProN","Noto Serif CJK JP","Noto Serif JP",serif')
JP = '"Yu Mincho","YuMincho","Hiragino Mincho ProN","Noto Serif CJK JP","Noto Serif JP","MS Mincho",serif'
MONO = 'ui-monospace,"SF Mono","Cascadia Mono",Consolas,"DejaVu Sans Mono",monospace'


# ── the brush ───────────────────────────────────────────────────────────────

def f(v: float) -> str:
    return f"{v:.1f}"


def poly(points) -> str:
    return "M" + " L".join(f"{f(x)} {f(y)}" for x, y in points)


def enso():
    """One ensō in a 200×200 box: filled body, centre line, dry-brush streaks."""
    rng = random.Random(SEED)
    cx = cy = 100.0
    R, start, sweep, n = 70.0, math.radians(152), math.radians(326), 260

    def wob(t, terms):
        return sum(a * math.sin(fr * t * 2 * math.pi + p) for a, fr, p in terms)

    r_t = [(2.4, 1.0, 0.3), (1.1, 2.3, 1.9), (0.5, 5.1, 0.7)]
    o_t = [(0.55, 7.0, 0.2), (0.35, 13.0, 2.1), (0.25, 23.0, 4.0)]
    i_t = [(0.5, 6.0, 1.3), (0.35, 15.0, 0.4), (0.25, 21.0, 3.3)]

    def width(t):
        base = 17.5
        if t < 0.05:  # pressed landing
            return base * (0.82 + 0.18 * t / 0.05)
        w = base * (1 - 0.86 * ((t - 0.05) / 0.95) ** 1.7)  # long taper
        if t > 0.9:  # flick off the paper
            w *= max(0.0, 1 - ((t - 0.9) / 0.1) ** 1.4) * 0.9 + 0.1
        return max(w, 0.35)

    def at(th, r):
        return cx + r * math.cos(th), cy + r * math.sin(th)

    outer, inner, spine = [], [], []
    for k in range(n + 1):
        t = k / n
        th = start + sweep * t
        rc = R + wob(t, r_t)
        w = width(t)
        outer.append(at(th, rc + w / 2 + wob(t, o_t)))
        inner.append(at(th, rc - w / 2 + wob(t, i_t)))
        spine.append((th, rc))

    # rounded cap where the brush lands
    th0, rc0 = spine[0]
    w0 = width(0)
    nrm, back = (math.cos(th0), math.sin(th0)), (math.sin(th0), -math.cos(th0))
    cap = []
    for k in range(1, 12):
        a = math.pi * k / 12
        off_r, off_b = (w0 / 2) * math.cos(a), (w0 / 2) * math.sin(a) * 0.7
        cap.append((cx + rc0 * math.cos(th0) + nrm[0] * off_r + back[0] * off_b,
                    cy + rc0 * math.sin(th0) + nrm[1] * off_r + back[1] * off_b))

    body = poly(outer + inner[::-1] + cap[::-1]) + " Z"

    guide_pts = [at(start - 0.14, R)] + [at(th, rc) for th, rc in spine[::4]] + [at(*spine[-1])]
    guide_len = sum(math.dist(a, b) for a, b in zip(guide_pts, guide_pts[1:]))

    streaks = []
    for _ in range(9):
        off = rng.uniform(-6.5, 6.5)
        t0 = rng.uniform(0.42, 0.7)
        t1 = min(1.0, t0 + rng.uniform(0.18, 0.4))
        seg = []
        for k in range(40):
            t = t0 + (t1 - t0) * k / 39
            th = start + sweep * t
            seg.append(at(th, R + wob(t, r_t) + off * width(t) / 17.5))
        streaks.append((poly(seg), round(rng.uniform(0.5, 1.3), 2),
                        f"{rng.randint(4, 14)} {rng.randint(2, 6)}"))
    return body, poly(guide_pts), guide_len, streaks


def brush_rule(x0, y0, length, thick):
    """A single horizontal stroke, heavy at the start, dry at the end."""
    rng = random.Random(SEED + 1)
    top, bot = [], []
    for k in range(61):
        t = k / 60
        h = thick * (1 - t) ** 0.85 + 0.3
        dy = math.sin(t * 5.1 + 0.4) * 0.8
        top.append((x0 + length * t, y0 + dy - h / 2 + rng.uniform(-0.15, 0.15)))
        bot.append((x0 + length * t, y0 + dy + h / 2 + rng.uniform(-0.15, 0.15)))
    return poly(top + bot[::-1]) + " Z"


# ── svg ─────────────────────────────────────────────────────────────────────

def defs(p):
    return f"""
  <filter id="rough" x="-6%" y="-6%" width="112%" height="112%">
    <feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="7"/>
    <feDisplacementMap in="SourceGraphic" scale="3.2"/>
  </filter>
  <filter id="edge" x="-2%" y="-4%" width="104%" height="108%">
    <feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="3" seed="11"/>
    <feDisplacementMap in="SourceGraphic" scale="7"/>
  </filter>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" seed="3" stitchTiles="stitch"/>
    <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  3.2 0 0 0 -1.75"/>
    <feComposite in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="fibre" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.012 0.09" numOctaves="2" seed="5"/>
    <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.4 0 0 0 -1.3"/>
    <feComposite in2="SourceGraphic" operator="in"/>
  </filter>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="16"/>
  </filter>
  <radialGradient id="wash" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="{p['ink']}" stop-opacity="0.07"/>
    <stop offset="1" stop-color="{p['ink']}" stop-opacity="0"/>
  </radialGradient>"""


def style(glen: float) -> str:
    return f"""
  .serif {{ font-family: {SERIF}; }}
  .jp {{ font-family: {JP}; }}
  .mono {{ font-family: {MONO}; }}
  .draw {{ animation: draw 2s cubic-bezier(.55,.05,.3,1) .2s both; }}
  .fade {{ animation: fade 1s ease-out 1.7s both; }}
  @keyframes draw {{ from {{ stroke-dashoffset: {glen:.1f}; }} to {{ stroke-dashoffset: 0; }} }}
  @keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @media (prefers-reduced-motion: reduce) {{ .draw, .fade {{ animation: none; }} }}"""


def seal_group(p, x, y, size=1.0, rotate=-4):
    """Vermilion name seal: 天馬 (tenma, the heavenly horse; Pegasus)."""
    return f"""
  <g transform="translate({x} {y}) rotate({rotate}) scale({size})" filter="url(#rough)">
    <rect width="40" height="52" rx="3" fill="{p['red']}"/>
    <rect x="3.2" y="3.2" width="33.6" height="45.6" rx="1.5" fill="none" stroke="{p['paper']}" stroke-width="1.3"/>
    <text x="20" y="23.5" text-anchor="middle" class="jp" font-size="17.5" font-weight="700" fill="{p['paper']}">天</text>
    <text x="20" y="44" text-anchor="middle" class="jp" font-size="17.5" font-weight="700" fill="{p['paper']}">馬</text>
  </g>"""


def banner(theme):
    p = PALETTES[theme]
    body, guide, glen, streaks = enso()
    streak_svg = "\n      ".join(
        f'<path d="{d}" fill="none" stroke="#000" stroke-width="{w}" stroke-dasharray="{dash}"/>'
        for d, w, dash in streaks)

    eclipse = ""
    if theme == "dark":
        eclipse = f"""
  <circle cx="180" cy="150" r="100" fill="{p['red']}" opacity="0.26" filter="url(#glow)"/>
  <circle cx="180" cy="150" r="86" fill="#060505"/>"""

    vertical = "".join(
        f'<text x="951" y="{78 + i * 27}" text-anchor="middle" class="jp" font-size="19" fill="{p["ink3"]}">{ch}</text>'
        for i, ch in enumerate("独行道"))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 300" width="1000" height="300" role="img" aria-labelledby="title">
<title id="title">pegaSUS · 天馬</title>
<!-- drawn by gen.py, seed {SEED}. theme: {theme} -->
<style>{style(glen)}
</style>
<defs>{defs(p)}
  <mask id="reveal" maskUnits="userSpaceOnUse" x="0" y="0" width="200" height="200">
    <path class="draw" d="{guide}" fill="none" stroke="#fff" stroke-width="34"
          stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{glen:.1f} {glen:.1f}"/>
      {streak_svg}
  </mask>
</defs>

<g filter="url(#edge)">
  <rect x="10" y="10" width="980" height="280" fill="{p['paper']}"/>
  <rect x="10" y="10" width="980" height="280" fill="{p['speck']}" opacity="{p['speck_op']}" filter="url(#fibre)"/>
  <rect x="10" y="10" width="980" height="280" fill="{p['speck']}" opacity="{p['speck_op']}" filter="url(#grain)"/>
</g>
<ellipse cx="560" cy="170" rx="330" ry="120" fill="url(#wash)"/>
{eclipse}
<g transform="translate(40 10) scale(1.4)">
  <path d="{body}" fill="{p['enso']}" filter="url(#rough)" mask="url(#reveal)"/>
</g>
{seal_group(p, 284, 206)}

<g class="fade">
  <text x="355" y="144" class="serif" font-size="74" letter-spacing="1" fill="{p['ink']}">pegaSUS</text>
  <text x="361" y="199" class="serif" font-size="23" fill="{p['ink2']}"><tspan class="jp" font-size="21">天馬</tspan><tspan dx="10" fill="{p['ink3']}">·</tspan><tspan dx="10" font-style="italic">tenma</tspan></text>
  <path d="{brush_rule(360, 224, 320, 3.2)}" fill="{p['ink']}" opacity="0.8" filter="url(#rough)"/>
</g>

<g class="fade">
  {vertical}
  <rect x="947" y="160" width="8" height="8" fill="{p['red']}" transform="rotate(45 951 164)"/>
  <text x="951" y="194" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="1" fill="{p['ink3']}">1645</text>
</g>
</svg>
"""


def brush_line(x0, x1, y, thick, seed):
    """A long horizontal stroke, tapered at both ends."""
    rng = random.Random(seed)
    top, bot = [], []
    for k in range(121):
        t = k / 120
        h = thick * math.sin(math.pi * t) ** 0.45 + 0.25
        dy = math.sin(t * 7.3 + 1.1) * 0.7
        xx = x0 + (x1 - x0) * t
        top.append((xx, y + dy - h / 2 + rng.uniform(-0.12, 0.12)))
        bot.append((xx, y + dy + h / 2 + rng.uniform(-0.12, 0.12)))
    return poly(top + bot[::-1]) + " Z"


def timeline(theme, cves, numbers):
    """One ink drop per CVE along a brush line: size is the score, red is critical."""
    p = PALETTES[theme]
    days = sorted(date.fromisoformat(c["published"]) for c in cves)
    start = (date(days[0].year, days[0].month, 1) - timedelta(days=1)).replace(day=1)
    end = date(days[-1].year, 12, 31)
    X0, X1, Y, STEP = 40, 960, 58, 25

    def x(d):
        return X0 + (X1 - X0) * (d - start).days / (end - start).days

    ticks = []
    d = start
    while d <= end:
        if d.month == 1 or d == start:
            ticks.append(f'<line x1="{f(x(d))}" y1="{Y + 7}" x2="{f(x(d))}" y2="{Y + 17}" stroke="{p["ink3"]}" stroke-width="1"/>'
                         f'<text x="{f(x(d) + 5)}" y="{Y + 31}" class="mono" font-size="11" fill="{p["ink3"]}">{d.year}</text>')
        else:
            ticks.append(f'<circle cx="{f(x(d))}" cy="{Y + 11}" r="1.1" fill="{p["ink3"]}" opacity="0.7"/>')
        d = (d.replace(day=28) + timedelta(days=4)).replace(day=1)

    placed, drops = [], []
    for i, c in enumerate(sorted(cves, key=lambda c: (c["published"], c["id"]))):
        cx, r = x(date.fromisoformat(c["published"])), 4.0 + 0.9 * c["cvss"]
        for off in (0, -1, 1, -2, 2):
            cy = Y + off * STEP
            if all(math.hypot(cx - px, cy - py) > r + pr + 1.5 for px, py, pr in placed):
                break
        placed.append((cx, cy, r))
        fill = p["red"] if c["severity"] == "critical" else p["ink"]
        drops.append(
            f'<g class="drop" style="animation-delay:{0.25 + i * 0.09:.2f}s">'
            f'<title>{c["id"]} · {c["cvss"]:.1f} {c["severity"]} · {c["published"]}</title>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{r:.1f}" fill="{fill}" filter="url(#blot)"/>'
            f'<text x="{f(cx)}" y="{f(cy + r * 0.36)}" text-anchor="middle" class="jp" font-size="{r * 1.02:.1f}" '
            f'fill="{p["paper"]}">{kanji(numbers[c["id"]])}</text></g>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 100" width="1000" height="100" role="img" aria-labelledby="title">
<title id="title">{len(cves)} CVEs, {days[0]:%b %Y} to {days[-1]:%b %Y}</title>
<!-- drawn by gen.py, seed {SEED}. theme: {theme} -->
<style>
  .jp {{ font-family: {JP}; }}
  .mono {{ font-family: {MONO}; }}
  .drop {{ animation: drop .7s cubic-bezier(.3,1.4,.5,1) both; transform-box: fill-box; transform-origin: center; }}
  @keyframes drop {{ from {{ opacity: 0; transform: scale(.4); }} to {{ opacity: 1; transform: scale(1); }} }}
  @media (prefers-reduced-motion: reduce) {{ .drop {{ animation: none; }} }}
</style>
<defs>
  <filter id="rough" x="-2%" y="-50%" width="104%" height="200%">
    <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="7"/>
    <feDisplacementMap in="SourceGraphic" scale="2.4"/>
  </filter>
  <filter id="blot" x="-30%" y="-30%" width="160%" height="160%">
    <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="2" seed="13"/>
    <feDisplacementMap in="SourceGraphic" scale="3.2"/>
  </filter>
</defs>
<path d="{brush_line(X0 - 14, X1 + 14, Y, 2.6, SEED + 2)}" fill="{p['ink']}" opacity="{0.6 if theme == 'light' else 0.45}" filter="url(#rough)"/>
{"".join(ticks)}
{"".join(drops)}
</svg>
"""


def ridge(seed, base, amp, x0=10, x1=990):
    """One mountain ridge as a list of points, rough but continuous."""
    rng = random.Random(seed)
    waves = [(amp / (k + 1) ** 1.15, (k + 1) * rng.uniform(0.7, 1.3), rng.uniform(0, 6.3)) for k in range(9)]
    return [(x, base - abs(sum(a * math.sin(w * x / 150 + ph) for a, w, ph in waves)))
            for x in range(x0, x1 + 1, 5)]


# The wind in the reeds. Not random.
REEDS = (133, 0x19b661cfefbb1dd92fb1dd7f93367939fd)


def scene(theme):
    """Closing scene: a planted sword on a hill, reeds, far mountains."""
    p = PALETTES[theme]
    rng = random.Random(SEED + 9)

    hills = ""
    for i, (base, amp, op) in enumerate([(150, 46, 0.16), (172, 34, 0.26)]):
        pts = [(10, 215)] + ridge(SEED + 20 + i, base, amp) + [(990, 215)]
        hills += f'<path d="{poly(pts)} Z" fill="url(#mist)" opacity="{op}"/>'

    def ground(x):
        return 206 - 20 * math.exp(-((x - 640) / 150) ** 2) + 1.5 * math.sin(x / 37)

    earth = poly([(x, ground(x)) for x in range(10, 991, 10)] + [(990, 232), (10, 232)]) + " Z"

    earth_fill = p["ink"] if theme == "light" else "#2b2723"

    n, word = REEDS
    reeds = []
    for i in range(n):
        x = 34 + i * 932 / (n - 1)
        side = 1 if word >> (n - 1 - i) & 1 else -1
        h, lean, y = rng.uniform(17, 36), side * rng.uniform(7, 12), ground(x) + 2
        reeds.append(f'<path d="M{f(x)} {f(y)} q{f(lean * .1)} {f(-h * .65)} {f(lean)} {f(-h)}"/>')

    # gusts: neighbouring reeds sway together, each clump a little later than the last
    clumps = [reeds[i:i + 7] for i in range(0, n, 7)]
    swaying = "".join(f'<g class="sway" style="animation-delay:{i * 0.28 - 9:.2f}s">{"".join(c)}</g>'
                      for i, c in enumerate(clumps))

    # petals fall by day, embers rise by night
    drift = []
    for i in range(6 if theme == "light" else 9):
        x, t = rng.uniform(90, 800), rng.uniform(13, 20)
        when = f'style="animation-duration:{t:.1f}s;animation-delay:{-t * rng.random():.1f}s"'
        if theme == "light":
            drift.append(f'<g transform="translate({f(x)} 20)"><path class="petal" {when} d="M0 0 Q5 -4.5 9.5 0 Q5 3.5 0 0 Z"/></g>')
        else:
            drift.append(f'<g transform="translate({f(x)} 205)"><circle class="ember" {when} r="{rng.uniform(1.1, 2.1):.1f}"/></g>')

    if theme == "dark":
        sun = (f'<circle cx="300" cy="88" r="40" fill="{p["red"]}" opacity="0.35" filter="url(#glow)"/>'
               f'<circle cx="300" cy="88" r="34" fill="#060505" stroke="{p["red"]}" stroke-width="2.4" filter="url(#rough)"/>')
    else:
        sun = f'<circle cx="300" cy="88" r="34" fill="{p["red"]}" opacity="0.88" filter="url(#rough)"/>'

    birds = "".join(f'<path d="M{x} {y} q{w * .5} {-w * .55} {w} 0 q{w * .5} {-w * .55} {w} 0"/>'
                    for x, y, w in [(402, 62, 8), (430, 50, 6), (451, 66, 5)])

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 240" width="1000" height="240" role="img" aria-labelledby="title">
<title id="title">A sword planted on a hill among reeds</title>
<!-- drawn by gen.py, seed {SEED}. theme: {theme}. which way does the wind blow? -->
<style>
  .jp {{ font-family: {JP}; }}
  .sway {{ transform-origin: 0 206px; animation: sway 5.5s ease-in-out infinite alternate; }}
  .cloth {{ transform-origin: -2px -95px; animation: cloth 2.7s ease-in-out infinite alternate; }}
  .petal, .ember {{ opacity: 0; animation: petal linear infinite; }}
  .ember {{ animation-name: ember; }}
  @keyframes sway {{ from {{ transform: skewX(3deg); }} to {{ transform: skewX(-8deg); }} }}
  @keyframes cloth {{ from {{ transform: rotate(-7deg); }} to {{ transform: rotate(9deg) scaleX(1.08); }} }}
  @keyframes petal {{
    0% {{ opacity: 0; transform: translate(0,0) rotate(0deg); }} 12% {{ opacity: .85; }}
    50% {{ transform: translate(75px,80px) rotate(190deg); }} 85% {{ opacity: .85; }}
    100% {{ opacity: 0; transform: translate(130px,175px) rotate(330deg); }}
  }}
  @keyframes ember {{
    0% {{ opacity: 0; transform: translate(0,0); }} 15% {{ opacity: .95; }} 45% {{ transform: translate(22px,-70px); }}
    75% {{ opacity: .5; }} 100% {{ opacity: 0; transform: translate(50px,-165px); }}
  }}
  @media (prefers-reduced-motion: reduce) {{ .sway, .cloth, .petal, .ember {{ animation: none; }} }}
</style>
<defs>{defs(p)}
  <linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{p['ink']}"/><stop offset="1" stop-color="{p['ink']}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="sheet"><rect x="10" y="10" width="980" height="220"/></clipPath>
</defs>
<g filter="url(#edge)">
  <rect x="10" y="10" width="980" height="220" fill="{p['paper']}"/>
  <rect x="10" y="10" width="980" height="220" fill="{p['speck']}" opacity="{p['speck_op']}" filter="url(#fibre)"/>
  <rect x="10" y="10" width="980" height="220" fill="{p['speck']}" opacity="{p['speck_op']}" filter="url(#grain)"/>
  <g clip-path="url(#sheet)">{hills}<path d="{earth}" fill="{earth_fill}" opacity="0.9"/></g>
</g>
{sun}
<g fill="none" stroke="{p['ink2']}" stroke-width="1.4" stroke-linecap="round">{birds}</g>
<g transform="translate(640 190) rotate(7)" fill="{p['ink']}" filter="url(#rough)">
  <path d="M-2.6 6 Q-5.5 -42 -2.4 -88 L2.4 -88 Q-0.4 -42 2.6 6 Z"/>
  <rect x="-9" y="-92" width="18" height="4" rx="1.6"/>
  <path d="M-2.6 -92 Q-2 -108 0.6 -122 L5.2 -121 Q2.8 -107 2.6 -92 Z"/>
</g>
<g transform="translate(640 190) rotate(7)">
  <path class="cloth" d="M-2 -97 Q-17 -91 -22 -79 Q-24 -73 -30 -71 Q-20 -70 -17 -78 Q-12 -89 -1 -92 Z" fill="{p['red']}"/>
</g>
<g fill="none" stroke="{p['ink']}" stroke-width="1.5" stroke-linecap="round">{swaying}</g>
<g fill="{p['red']}" clip-path="url(#sheet)">{"".join(drift)}</g>
{seal_group(p, 912, 42, 0.8)}
</svg>
"""


def heading(theme, jp, latin):
    """A section title written with the brush."""
    p = PALETTES[theme]
    ink = p["ink"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 76" width="420" height="76" role="img" aria-labelledby="title">
<title id="title">{latin}</title>
<!-- drawn by gen.py, seed {SEED}. theme: {theme} -->
<style>
  .jp {{ font-family: {JP}; }}
  .serif {{ font-family: {SERIF}; }}
</style>
<defs><filter id="rough" x="-4%" y="-30%" width="108%" height="160%">
  <feTurbulence type="fractalNoise" baseFrequency="0.07" numOctaves="2" seed="7"/>
  <feDisplacementMap in="SourceGraphic" scale="2.2"/>
</filter></defs>
<g fill="{ink}" filter="url(#rough)">
  <text x="2" y="46" class="jp" font-size="46" font-weight="700">{jp}</text>
  <path d="{brush_rule(3, 65, 400, 5)}"/>
</g>
<text x="{len(jp) * 46 + 18}" y="45" class="serif" font-size="27" fill="{ink}">{latin}</text>
</svg>
"""


# ── the ledger ──────────────────────────────────────────────────────────────

def kanji(n: int) -> str:
    d = "〇一二三四五六七八九"
    if n < 10:
        return d[n]
    tens, ones = divmod(n, 10)
    return ("" if tens == 1 else d[tens]) + "十" + (d[ones] if ones else "")


def blade(score: float) -> str:
    filled = int(score + 0.5)
    return "━" * filled + "╌" * (10 - filled)


def e(s: str) -> str:
    return html.escape(s, quote=False)


def advisory_link(url: str) -> str:
    """Short label for a vendor/database advisory; the full ID goes in the hover title."""
    if m := re.search(r"/advisories/(GHSA-[\w-]+)", url):
        return f'[GHSA]({url} "{m.group(1)}")'
    if m := re.search(r"(misa-\d{4}-\d+)", url):
        return f'[MISA]({url} "{m.group(1).upper()}")'
    if "patchstack.com" in url:
        return f'[Patchstack]({url} "Patchstack database")'
    return f"[advisory]({url})"


def numbering(cves):
    chrono = sorted(cves, key=lambda c: (c["published"], c["id"]))
    return {c["id"]: i + 1 for i, c in enumerate(chrono)}


def ledger(cves, tally, names):
    sev = tally["severity"]
    parts = [f"{sev[k]} {k}" for k in ("critical", "high", "medium", "low") if sev.get(k)]
    days = sorted(c["published"] for c in cves)
    lines = [
        '<p align="center">',
        "  <picture>",
        f'    <source media="(prefers-color-scheme: dark)" srcset="assets/{names["timeline-dark"]}">',
        f'    <source media="(prefers-color-scheme: light)" srcset="assets/{names["timeline-light"]}">',
        f'    <img src="assets/{names["timeline-light"]}" width="100%" '
        f'alt="Timeline of {tally["total"]} CVEs, {days[0][:7]} to {days[-1][:7]}">',
        "  </picture>",
        "</p>",
        "",
        f"<sub>{tally['total']} CVEs: {' · '.join(parts)}. One drop per CVE, sized by score and numbered as below; "
        "red is critical. Highest score first. Each ID opens its cve.org record, the link under it the advisory.</sub>",
        "",
        "| | CVE | target | finding | CVSS |",
        "| :-: | :-- | :-- | :-- | :-- |",
    ]
    number = numbering(cves)
    for c in sorted(cves, key=lambda c: (c["cvss"], c["published"], c["id"]), reverse=True):
        cid = c["id"]
        idcell = f"[{cid}](https://www.cve.org/CVERecord?id={cid})"
        if c.get("shared"):
            idcell += "&nbsp;†"
        idcell += f"<br><sub>{c['published']}"
        if c.get("advisory"):
            idcell += f" · {advisory_link(c['advisory'])}"
        if c.get("poc"):
            idcell += f" · [PoC]({c['poc']})"
        idcell += "</sub>"
        sevword = f"<b>{c['severity']}</b>" if c["severity"] == "critical" else c["severity"]
        src = f" · {c['score_source']}" if c.get("score_source") else ""
        lines.append(" | ".join([
            f"| {kanji(number[cid])}",
            idcell,
            f"**{e(c['target'])}**<br><sub>{e(c['component'])}</sub>",
            f"{e(c['finding'])}<br><sub>{e(c['access'])}</sub>",
            f"<code>{c['cvss']:.1f}&nbsp;{blade(c['cvss'])}</code><br><sub>{sevword} · v{c['cvss_version']}{src}</sub> |",
        ]))
    lines += [
        "",
        "<details>",
        "<summary><sub>affected and fixed versions</sub></summary>",
        "",
        "| CVE | affected | fixed in |",
        "| :-- | :-- | :-- |",
    ]
    for c in sorted(cves, key=lambda c: (c["cvss"], c["published"], c["id"]), reverse=True):
        lines.append(f"| {c['id']} | {e(c['affected'])} | {e(c['fixed'])} |")
    lines += [
        "",
        "</details>",
        "",
        "<sub>† shared credit: the record names other researchers as well. Scores are the CNA's own, "
        "in whichever CVSS version it published. CVE-2025-52913's record carries no score, so its 9.8 is NVD's.</sub>",
    ]
    return "\n".join(lines)


def pattern(cves):
    """What the ledger has in common, counted rather than claimed."""
    words = "zero one two three four five six seven eight nine ten".split()

    def say(n):
        return words[n] if n < len(words) else str(n)
    access = sum(c["finding"] in ("Missing authorization", "Broken access control") for c in cves)
    preauth = sum(c["access"] == "unauthenticated" for c in cves)
    return (f"{say(access).capitalize()} of these {say(len(cves))} are the same cut: an access check that was missing "
            f"or didn't hold. {say(preauth).capitalize()} needed no login at all.")


def replace_block(text, name, body):
    new, hits = re.subn(rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)",
                        lambda m: m.group(1) + body + "\n" + m.group(2), text, flags=re.S)
    if hits != 1:
        raise SystemExit(f"README.md needs exactly one <!-- {name}:start --> ... <!-- {name}:end --> block")
    return new


def main():
    cves = json.loads((ROOT / "cves.json").read_text(encoding="utf-8"))
    tally = {"total": len(cves), "severity": Counter(c["severity"] for c in cves)}

    # Fingerprinted filenames (banner-dark.<sha256[:8]>.svg): GitHub caches repo
    # images by path and its /raw/ redirect drops query strings, so a changed
    # image needs a new name to show up straight away.
    ASSETS.mkdir(exist_ok=True)
    drawn = {f"banner-{theme}": banner(theme) for theme in PALETTES}
    drawn.update({f"timeline-{theme}": timeline(theme, cves, numbering(cves)) for theme in PALETTES})
    drawn.update({f"scene-{theme}": scene(theme) for theme in PALETTES})
    drawn.update({f"record-{theme}": heading(theme, "戦績", "Record") for theme in PALETTES})
    names = {}
    for stem, svg in drawn.items():
        data = svg.encode("utf-8")
        names[stem] = f"{stem}.{hashlib.sha256(data).hexdigest()[:8]}.svg"
        for old in ASSETS.glob(f"{stem}*.svg"):
            if re.fullmatch(rf"{stem}(\.[0-9a-f]{{8}})?\.svg", old.name) and old.name != names[stem]:
                old.unlink()
        (ASSETS / names[stem]).write_bytes(data)

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"assets/(banner-light|banner-dark|scene-light|scene-dark|record-light|record-dark)(?:\.[0-9a-f]{8})?\.svg(?:\?v=[0-9a-f]+)?",
                  lambda m: f"assets/{names[m.group(1)]}", text)
    text = replace_block(text, "ledger", ledger(cves, tally, names))
    text = replace_block(text, "pattern", pattern(cves))
    readme.write_text(text, encoding="utf-8", newline="\n")
    print(f"drew banners, timeline and scene; ledger of {tally['total']} CVEs written")


if __name__ == "__main__":
    main()
