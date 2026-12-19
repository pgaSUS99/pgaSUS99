#!/usr/bin/env python3
"""Draws the ink banners and rewrites the CVE ledger in README.md.

    python gen.py

Add a CVE to cves.json, run this, commit. Stdlib only, no network.
Deterministic: the brush is seeded with 1645, the year Musashi wrote
the Dokkōdō, so the same input always produces the same bytes.
"""
from __future__ import annotations

import hashlib
import html
import json
import math
import random
import re
from collections import Counter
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
<title id="title">Dahmani Toumi (pegaSUS)</title>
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
  <text x="357" y="146" class="serif" font-size="62" letter-spacing="0.4" fill="{p['ink']}">Dahmani Toumi</text>
  <text x="360" y="185" class="serif" font-size="23" fill="{p['ink2']}"><tspan font-style="italic">pegaSUS</tspan><tspan dx="10" fill="{p['ink3']}">·</tspan><tspan class="jp" dx="10" font-size="20">天馬</tspan></text>
  <path d="{brush_rule(360, 214, 390, 3.2)}" fill="{p['ink']}" opacity="0.8" filter="url(#rough)"/>
</g>

<g class="fade">
  {vertical}
  <rect x="947" y="160" width="8" height="8" fill="{p['red']}" transform="rotate(45 951 164)"/>
  <text x="951" y="194" text-anchor="middle" class="mono" font-size="9.5" letter-spacing="1" fill="{p['ink3']}">1645</text>
</g>
</svg>
"""


def seal_svg():
    """Standalone seal for the footer; glyphs are cut out so it sits on either theme."""
    red = PALETTES["light"]["red"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 60" width="48" height="60" role="img" aria-labelledby="title">
<title id="title">天馬 — tenma, the heavenly horse</title>
<style>.jp {{ font-family: {JP}; }}</style>
<defs>
  <filter id="rough" x="-10%" y="-10%" width="120%" height="120%">
    <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="7"/>
    <feDisplacementMap in="SourceGraphic" scale="2.4"/>
  </filter>
  <mask id="cut" maskUnits="userSpaceOnUse" x="0" y="0" width="48" height="60">
    <rect width="48" height="60" fill="#fff"/>
    <rect x="7.2" y="7.2" width="33.6" height="45.6" rx="1.5" fill="none" stroke="#000" stroke-width="1.3"/>
    <text x="24" y="27.5" text-anchor="middle" class="jp" font-size="17.5" font-weight="700" fill="#000">天</text>
    <text x="24" y="48" text-anchor="middle" class="jp" font-size="17.5" font-weight="700" fill="#000">馬</text>
  </mask>
</defs>
<g filter="url(#rough)"><rect x="4" y="4" width="40" height="52" rx="3" fill="{red}" mask="url(#cut)"/></g>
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


def ledger(cves, tally):
    sev = tally["severity"]
    parts = [f"{sev[k]} {k}" for k in ("critical", "high", "medium", "low") if sev.get(k)]
    lines = [
        f"<sub>{tally['total']} CVEs: {' · '.join(parts)}. Newest first; every ID opens its record on cve.org.</sub>",
        "",
        "| | CVE | target | finding | CVSS |",
        "| :-: | :-- | :-- | :-- | :-- |",
    ]
    chrono = sorted(cves, key=lambda c: (c["published"], c["id"]))
    number = {c["id"]: i + 1 for i, c in enumerate(chrono)}
    for c in sorted(cves, key=lambda c: (c["published"], c["id"]), reverse=True):
        cid = c["id"]
        idcell = f"[{cid}](https://www.cve.org/CVERecord?id={cid})"
        if c.get("shared"):
            idcell += "&nbsp;†"
        idcell += f"<br><sub>{c['published']}"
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
    for c in sorted(cves, key=lambda c: (c["published"], c["id"]), reverse=True):
        lines.append(f"| {c['id']} | {e(c['affected'])} | {e(c['fixed'])} |")
    lines += [
        "",
        "</details>",
        "",
        "<sub>† shared credit: the record names other researchers as well. Scores are the CNA's own, "
        "in whichever CVSS version it published. CVE-2025-52913's record carries no score, so its 9.8 is NVD's.</sub>",
    ]
    return "\n".join(lines)


def main():
    cves = json.loads((ROOT / "cves.json").read_text(encoding="utf-8"))
    tally = {"total": len(cves), "severity": Counter(c["severity"] for c in cves)}

    # Fingerprinted filenames (banner-dark.<sha256[:8]>.svg): GitHub caches repo
    # images by path and its /raw/ redirect drops query strings, so a changed
    # image needs a new name to show up straight away.
    ASSETS.mkdir(exist_ok=True)
    drawn = {f"banner-{theme}": banner(theme) for theme in PALETTES}
    drawn["seal"] = seal_svg()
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
    text = re.sub(r"assets/(banner-light|banner-dark|seal)(?:\.[0-9a-f]{8})?\.svg(?:\?v=[0-9a-f]+)?",
                  lambda m: f"assets/{names[m.group(1)]}", text)
    new, hits = re.subn(r"(<!-- ledger:start -->\n).*?(<!-- ledger:end -->)",
                        lambda m: m.group(1) + ledger(cves, tally) + "\n" + m.group(2), text, flags=re.S)
    if hits != 1:
        raise SystemExit("README.md needs exactly one <!-- ledger:start --> ... <!-- ledger:end --> block")
    readme.write_text(new, encoding="utf-8", newline="\n")
    print(f"drew 2 banners + seal, ledger of {tally['total']} CVEs written")


if __name__ == "__main__":
    main()
