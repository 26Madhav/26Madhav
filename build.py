"""Generates the SVGs in ./assets for the 26Madhav profile README.
Run:  python3 build.py

Bump VERSION whenever you change a graphic. Each version gets new filenames
(header.v5.svg, ...) and README.md is repointed to them, so GitHub's image
cache can never show a stale copy.
"""
from __future__ import annotations

VERSION = 4

import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# ---------------------------------------------------------------- palette: charcoal + mauve
BG = "#1f1f22"                           # one solid charcoal
PANEL = "#28272b"
LINE = "#37353b"
INK, INK2, MUTED = "#efe9ee", "#bdb4bc", "#857e86"
MAUVE, MAUVE_DEEP = "#c79fbf", "#8f6b88"
ASH = "#77727c"                         # ask side of the book

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
SERIF = "'Iowan Old Style', 'Palatino Linotype', Palatino, 'Book Antiqua', Georgia, serif"
CW = 0.6                                 # monospace advance, em


def e(s: str) -> str:
    return escape(s, {'"': "&quot;"})


def frame(w: int, h: int) -> str:
    return f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{BG}" stroke="{LINE}"/>'


def svg(w: int, h: int, body: str, label: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{e(label)}">\n'
            f"<title>{e(label)}</title>\n{body}\n</svg>\n")


def text(x, y, s, size=13, fill=INK, family=MONO, weight=None, anchor=None, extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    wt = f' font-weight="{weight}"' if weight else ""
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'fill="{fill}"{wt}{a} {extra}>{s}</text>')


# ================================================================ header
INTRO = ("Hey, I'm a pre-final year student at IIT Roorkee, interested in quant finance "
         "and machine learning. Building something interesting? I'd love to contribute.")


def header() -> str:
    W, H = 1000, 312
    out = [frame(W, H)]

    # --- left: name + intro
    x0 = 52
    out.append(text(x0 - 1, 112, "Madhav Bansal", 42, INK, SERIF, 500))
    out.append(f'<rect x="{x0}" y="132" width="44" height="2" rx="1" fill="{MAUVE}"/>')
    hl = lambda s: f'<tspan fill="{INK}">{s}</tspan>'
    lines = [
        "Hey, I'm a pre-final year student at IIT Roorkee,",
        f"interested in {hl('quant finance')} and {hl('machine learning')}.",
        "Building something interesting? I'd love to contribute.",
    ]
    for k, ln in enumerate(lines):
        out.append(text(x0, 172 + k * 28, ln, 17.5, INK2, SANS))

    # --- right: order book whose best queues drive P(ask up)
    px, py, pw, ph = 600, 30, 370, 252
    out.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{PANEL}" stroke="{LINE}"/>')
    out.append(text(px + 18, py + 24, "ORDER BOOK", 10.5, MUTED, extra='letter-spacing="1.8"'))
    out.append(f'<circle cx="{px+pw-22}" cy="{py+20}" r="3.5" fill="{MAUVE}">'
               f'<animate attributeName="opacity" values="1;0.2;1" dur="2.4s" repeatCount="indefinite"/></circle>')

    # (z1, z2) and the matching P(ask up) from a calibrated KBE surface
    states = [((4, 1), 0.21), ((3, 3), 0.50), ((1, 4), 0.79), ((6, 3), 0.46)]
    dur, kt = 12, "0;0.21;0.25;0.46;0.5;0.71;0.75;0.96;1"
    spline = ' calcMode="spline" keySplines="' + ";".join(["0.4 0 0.2 1"] * 8) + '"'

    def hold(vals):
        v = []
        for x in vals:
            v += [x, x]
        v.append(vals[0])
        return ";".join(f"{x:.1f}" for x in v)

    bar_x, unit, row_h, bh = px + 96, 40, 18, 11
    rng = random.Random(7)

    def wiggle(yc, color, op):
        base = rng.uniform(80, 200)
        vals = [base] + [max(36, min(240, base + rng.uniform(-60, 60))) for _ in range(3)] + [base]
        v = ";".join(f"{x:.0f}" for x in vals)
        return (f'<rect x="{bar_x}" y="{yc - bh/2}" height="{bh}" rx="2.5" fill="{color}" fill-opacity="{op}" '
                f'width="{vals[0]:.0f}"><animate attributeName="width" values="{v}" dur="{rng.uniform(5, 9):.1f}s" '
                f'repeatCount="indefinite" calcMode="spline" keySplines="0.4 0 0.2 1;0.4 0 0.2 1;0.4 0 0.2 1;0.4 0 0.2 1"/></rect>')

    y = py + 46
    for i, p in enumerate(["100.04", "100.03", "100.02", "100.01"]):
        yc = y + i * row_h
        out.append(text(px + 18, yc + 4, p, 11.5, MUTED))
        if i < 3:
            out.append(wiggle(yc, ASH, 0.55))
        else:
            out.append(text(px + 72, yc + 4, "z₁", 11, INK2))
            ws = [z1 * unit for (z1, _), _p in states]
            out.append(f'<rect x="{bar_x}" y="{yc - bh/2}" height="{bh}" rx="2.5" fill="#a59fa9" width="{ws[0]}">'
                       f'<animate attributeName="width" values="{hold(ws)}" keyTimes="{kt}" dur="{dur}s" '
                       f'repeatCount="indefinite"{spline}/></rect>')
    ymid = y + 4 * row_h - 3
    out.append(f'<line x1="{px+18}" x2="{px+pw-18}" y1="{ymid}" y2="{ymid}" stroke="{LINE}" stroke-dasharray="2 4"/>')
    y2 = ymid + 15
    for i, p in enumerate(["100.00", "99.99", "99.98", "99.97"]):
        yc = y2 + i * row_h
        out.append(text(px + 18, yc + 4, p, 11.5, MUTED))
        if i > 0:
            out.append(wiggle(yc, MAUVE_DEEP, 0.75))
        else:
            out.append(text(px + 72, yc + 4, "z₂", 11, INK2))
            ws = [z2 * unit for (_, z2), _p in states]
            out.append(f'<rect x="{bar_x}" y="{yc - bh/2}" height="{bh}" rx="2.5" fill="{MAUVE}" width="{ws[0]}">'
                       f'<animate attributeName="width" values="{hold(ws)}" keyTimes="{kt}" dur="{dur}s" '
                       f'repeatCount="indefinite"{spline}/></rect>')

    ry = y2 + 4 * row_h + 14
    out.append(f'<line x1="{px+18}" x2="{px+pw-18}" y1="{ry-14}" y2="{ry-14}" stroke="{LINE}"/>')
    switch = "0;0.23;0.48;0.73;0.98"
    for k, ((z1, z2), p) in enumerate(states):
        vis = ["0"] * 5
        vis[k] = "1"
        if k == 0:
            vis[4] = "1"
        s = (f'z₁={z1}  z₂={z2}  <tspan fill="{MUTED}">→</tspan>  P(ask↑) = '
             f'<tspan fill="{MAUVE}" font-weight="700">{p:.2f}</tspan>')
        out.append(f'<g opacity="{vis[0]}">{text(px + 18, ry + 6, s, 12.5, INK)}'
                   f'<animate attributeName="opacity" values="{";".join(vis)}" keyTimes="{switch}" '
                   f'dur="{dur}s" calcMode="discrete" repeatCount="indefinite"/></g>')
    gx, gw = px + 18, pw - 36
    out.append(f'<rect x="{gx}" y="{ry+17}" width="{gw}" height="4" rx="2" fill="#ffffff" fill-opacity="0.07"/>')
    gws = [p * gw for _, p in states]
    out.append(f'<rect x="{gx}" y="{ry+17}" height="4" rx="2" fill="{MAUVE}" width="{gws[0]:.1f}">'
               f'<animate attributeName="width" values="{hold(gws)}" keyTimes="{kt}" dur="{dur}s" '
               f'repeatCount="indefinite"{spline}/></rect>')

    return svg(W, H, "\n".join(out), "Madhav Bansal. " + INTRO)


# ================================================================ terminal (unchanged, minus me.rule)
def terminal() -> str:
    fs, lh, x0, y0 = 15, 28, 36, 86
    cw = fs * CW
    P, KW, ST, ID, AT = "#f2c14e", "#ff7b72", "#a5d6ff", INK, "#d2a8ff"
    lines = [
        ("in", [(KW, "from "), (ID, "madhav "), (KW, "import "), (ID, "me")]),
        ("in", [(ID, "me."), (AT, "interests")]),
        ("out", [(ID, "["), (ST, "'quant finance'"), (ID, ", "), (ST, "'machine learning'"), (ID, ", "),
                 (ST, "'building random stuff'"), (ID, "]")]),
        ("in", [(ID, "me."), (AT, "working_on")]),
        ("out", [(ID, "["), (ST, "'market microstructure'"), (ID, ", "), (ST, "'vibe coding :)'"), (ID, "]")]),
        ("in", [(ID, "me."), (AT, "toolbox")]),
        ("out", [(ID, "["), (ST, "'python'"), (ID, ", "), (ST, "'c++'"), (ID, ", "), (ST, "'numpy'"), (ID, ", "), (ST, "'scipy'"), (ID, ", "),
                 (ST, "'pandas'"), (ID, ", "), (ST, "'pytorch'"), (ID, ", "), (ST, "'scikit-learn'"), (ID, ", "),
                 (ST, "'claude code (obv)'"), (ID, "]")]),
        ("cursor", []),
    ]
    W, H = 1000, y0 + (len(lines) - 1) * lh + 36
    out = [frame(W, H)]
    out.append(f'<line x1="1" x2="{W-1}" y1="44" y2="44" stroke="{LINE}"/>')
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        out.append(f'<circle cx="{28 + i*20}" cy="22" r="6" fill="{c}"/>')
    out.append(text(W / 2, 27, "madhav@research: ~ — python3", 12, MUTED, anchor="middle"))

    t, per_char = 0.5, 0.055
    for i, (kind, segs) in enumerate(lines):
        y = y0 + i * lh
        if kind == "cursor":
            out.append(f'<g opacity="0">{text(x0, y, ">>>", fs, P)}'
                       f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></g>')
            out.append(f'<rect x="{x0 + 4*cw:.1f}" y="{y-14}" width="{cw:.1f}" height="18" fill="{INK}" opacity="0">'
                       f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" dur="1.1s" calcMode="discrete" '
                       f'begin="{t:.2f}s" repeatCount="indefinite"/></rect>')
            continue
        body = "".join(f'<tspan fill="{c}">{e(s)}</tspan>' for c, s in segs)
        n = sum(len(s) for _, s in segs)
        if kind == "in":
            cid, start = f"c{i}", x0 + 4 * cw
            steps = ";".join(f"{k*cw:.1f}" for k in range(n + 1))
            keyt = ";".join(f"{k/(n+1):.4f}" for k in range(n + 1))
            typ = n * per_char
            out.append(f'<clipPath id="{cid}"><rect x="{start:.1f}" y="{y-20}" height="28" width="0">'
                       f'<animate attributeName="width" values="{steps}" keyTimes="{keyt}" calcMode="discrete" '
                       f'begin="{t+0.25:.2f}s" dur="{typ:.2f}s" fill="freeze"/></rect></clipPath>')
            out.append(f'<g opacity="0">{text(x0, y, ">>>", fs, P)}'
                       f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></g>')
            out.append(f'<g clip-path="url(#{cid})">{text(f"{start:.1f}", y, body, fs)}</g>')
            t += 0.25 + typ + 0.25
        else:
            out.append(f'<g opacity="0">{text(x0, y, body, fs)}'
                       f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></g>')
            t += 0.35
    return svg(W, H, "\n".join(out),
               "Python session. me.interests: quant finance, machine learning, building random stuff. "
               "me.working_on: market microstructure, vibe coding :) "
               "me.toolbox: python, c++, numpy, scipy, pandas, pytorch, scikit-learn, claude code (obv).")


# ================================================================ footer
def footer() -> str:
    W, H = 1000, 70
    rng = random.Random(26)
    x, y, pts = 0.0, 40.0, []
    while x <= W:
        pts.append((x, y))
        x += 5
        y = max(10, min(62, y + rng.gauss(0, 2.2)))
    d = "M" + " L".join(f"{a:.0f} {b:.1f}" for a, b in pts)
    L = 1400
    body = (f'<defs><linearGradient id="fade" x1="0" x2="1">'
            f'<stop offset="0" stop-color="{MAUVE}" stop-opacity="0"/>'
            f'<stop offset="0.5" stop-color="{MAUVE}" stop-opacity="0.9"/>'
            f'<stop offset="1" stop-color="{MAUVE}" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="{d}" fill="none" stroke="url(#fade)" stroke-width="1.6" stroke-linejoin="round" '
            f'stroke-dasharray="{L}" stroke-dashoffset="{L}"><animate attributeName="stroke-dashoffset" '
            f'from="{L}" to="0" dur="4s" fill="freeze"/></path>')
    return svg(W, H, body, "divider")


if __name__ == "__main__":
    import re
    for old in OUT.glob("*.svg"):
        old.unlink()
    for stem, content in {"header": header(), "about": terminal(), "footer": footer()}.items():
        name = f"{stem}.v{VERSION}.svg"
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote assets/{name}  ({len(content)/1024:.1f} KB)")
    readme = Path(__file__).parent / "README.md"
    md = re.sub(r'src="assets/(header|about|footer)[^"]*"', rf'src="assets/\1.v{VERSION}.svg"', readme.read_text())
    readme.write_text(md)
    print(f"README.md now points at v{VERSION} images")
