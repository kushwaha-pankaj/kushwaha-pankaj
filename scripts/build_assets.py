"""Draws the animated SVGs used by the profile README.

Everything is plain SVG with CSS keyframes and SMIL, because GitHub shows
README images through a proxy that strips scripts and external fonts.
Run:  python scripts/build_assets.py   (writes into assets/)
"""

import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"

BG = "#0A0B14"
PANEL = "#10121E"
LINE = "#1F2338"
TEXT = "#ECEDF7"
MUTED = "#8E93B3"
DIM = "#5B607D"
PINK = "#F472B6"
VIOLET = "#A78BFA"
CYAN = "#22D3EE"
AMBER = "#FBBF24"
GREEN = "#34D399"
RED = "#F87171"

BASE_CSS = f"""
text{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
"""


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(stops, t):
    """Colour at position t (0..1) along a list of hex stops."""
    t = max(0.0, min(1.0, t))
    seg = t * (len(stops) - 1)
    i = min(int(seg), len(stops) - 2)
    f = seg - i
    a, b = hex2rgb(stops[i]), hex2rgb(stops[i + 1])
    return "#%02x%02x%02x" % tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg(w, h, title, css, body, defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<defs>{defs}</defs><style>{BASE_CSS}{css}</style>{body}</svg>"
    )


def panel(w, h, x=0, y=0, r=26):
    return (
        f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{r}" '
        f'fill="{BG}" stroke="{LINE}"/>'
    )


def dots_pattern(pid="dots", step=22, color="#171A2B"):
    return (
        f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1.1" fill="{color}"/></pattern>'
    )


# ---------------------------------------------------------------- pixel font
GLYPHS = {
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
}


def pixel_text(text):
    """Return (cells, columns) for text set in the 5x7 pixel font."""
    cells, col = [], 0
    for ch in text:
        if ch == " ":
            col += 3
            continue
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    cells.append((col + c, r))
        col += 6
    return cells, col - 1


# ---------------------------------------------------------------- hero
def hero():
    rnd = random.Random(7)
    W, H, CYCLE = 1200, 420, 9
    cells, cols = pixel_text("PANKAJ KUSHWAHA")
    size, step = 10, 12
    x0 = (W - cols * step) / 2
    y0 = 112

    variants = []
    for _ in range(16):
        dx, dy = rnd.uniform(-46, 46), rnd.uniform(-38, 38)
        variants.append((dx, dy))
    css = [f".c{{transform-box:fill-box;transform-origin:center;animation:{CYCLE}s cubic-bezier(.25,.7,.2,1) infinite both}}"]
    for i, (dx, dy) in enumerate(variants):
        css.append(
            f"@keyframes v{i}{{0%{{transform:translate({dx:.0f}px,{dy:.0f}px) scale(.35);opacity:0}}"
            f"9%{{opacity:.45}}"
            f"17%{{transform:translate({dx * .5:.0f}px,{dy * .5:.0f}px) scale(.7);opacity:.16}}"
            f"25%{{opacity:.6}}"
            f"38%,88%{{transform:translate(0,0) scale(1);opacity:1}}"
            f"100%{{transform:translate({dx:.0f}px,{dy:.0f}px) scale(.35);opacity:0}}}}"
            f".v{i}{{animation-name:v{i}}}"
        )

    name = []
    for (c, r) in cells:
        color = mix([PINK, VIOLET, CYAN], c / cols)
        v = rnd.randrange(16)
        d = rnd.uniform(0, .55)
        name.append(
            f'<rect class="c v{v}" style="animation-delay:{d:.2f}s" x="{x0 + c * step:.1f}" '
            f'y="{y0 + r * step}" width="{size}" height="{size}" rx="2.2" fill="{color}"/>'
        )

    # background noise that fades out as the name resolves
    css.append(
        f".n{{animation:{CYCLE}s linear infinite both}}"
        "@keyframes n0{0%{opacity:.55}8%{opacity:.12}16%{opacity:.5}26%{opacity:.18}40%,86%{opacity:.04}100%{opacity:.55}}"
        "@keyframes n1{0%{opacity:.15}6%{opacity:.5}14%{opacity:.1}22%{opacity:.45}40%,86%{opacity:.03}100%{opacity:.15}}"
        "@keyframes n2{0%{opacity:.4}11%{opacity:.08}19%{opacity:.4}30%{opacity:.12}40%,86%{opacity:.05}100%{opacity:.4}}"
        ".n0{animation-name:n0}.n1{animation-name:n1}.n2{animation-name:n2}"
    )
    noise = []
    palette = [PINK, VIOLET, CYAN, AMBER, "#3B3F5C"]
    for _ in range(260):
        x, y = rnd.uniform(24, W - 34), rnd.uniform(24, H - 34)
        s = rnd.choice([3, 4, 5, 6, 8])
        noise.append(
            f'<rect class="n n{rnd.randrange(3)}" style="animation-delay:{rnd.uniform(0, .6):.2f}s" '
            f'x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" rx="1" fill="{rnd.choice(palette)}"/>'
        )

    # timestep counter
    steps = [1000, 857, 714, 571, 428, 285, 142]
    tick = 0.43
    css.append(
        ".tk{opacity:0}"
        f".tk1{{animation:tk {CYCLE}s steps(1,end) infinite}}"
        f"@keyframes tk{{0%{{opacity:1}}{tick / CYCLE * 100:.2f}%,100%{{opacity:0}}}}"
        f".tk0{{animation:tk0 {CYCLE}s steps(1,end) infinite}}"
        "@keyframes tk0{0%{opacity:0}33.4%{opacity:1}88%,100%{opacity:0}}"
    )
    counter = []
    for i, s in enumerate(steps):
        counter.append(
            f'<text class="mono tk tk1" style="animation-delay:{i * tick:.2f}s" x="{W - 60}" y="66" '
            f'text-anchor="end" font-size="15" fill="{MUTED}">t = {s:>4}</text>'
        )
    counter.append(
        f'<text class="mono tk tk0" x="{W - 60}" y="66" text-anchor="end" font-size="15" fill="{GREEN}">t = 0  ✓</text>'
    )

    # scan sweep, progress bar, subtitle
    css.append(
        f".sweep{{animation:sweep {CYCLE}s ease-in-out infinite}}"
        "@keyframes sweep{0%,30%{transform:translateX(-260px);opacity:0}32%{opacity:1}46%{transform:translateX(1260px);opacity:1}47%,100%{transform:translateX(1260px);opacity:0}}"
        f".bar{{transform-box:fill-box;transform-origin:left;animation:bar {CYCLE}s cubic-bezier(.3,.6,.2,1) infinite}}"
        "@keyframes bar{0%{transform:scaleX(0)}38%,88%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
        f".sub{{animation:sub {CYCLE}s ease infinite}}"
        "@keyframes sub{0%,34%{opacity:0;transform:translateY(8px)}44%,88%{opacity:1;transform:translateY(0)}96%,100%{opacity:0}}"
        f".glow{{animation:glow {CYCLE}s ease-in-out infinite}}"
        "@keyframes glow{0%,30%{opacity:.15}45%{opacity:.6}88%{opacity:.4}100%{opacity:.15}}"
    )
    defs = (
        dots_pattern()
        + f'<radialGradient id="g" cx="50%" cy="45%" r="55%"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="sw" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="pb" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{VIOLET}"/>'
        f'<stop offset="1" stop-color="{CYAN}"/></linearGradient>'
        f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
    )
    body = (
        panel(W, H)
        + f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="url(#dots)"/>'
        + f'<ellipse class="glow" cx="{W / 2}" cy="160" rx="560" ry="170" fill="url(#g)"/>'
        + "".join(noise)
        + f'<text class="mono" x="60" y="66" font-size="15" fill="{MUTED}">'
        f'<tspan fill="{VIOLET}">sample</tspan>(prompt=<tspan fill="{AMBER}">"pankaj"</tspan>, steps=1000)</text>'
        + "".join(counter)
        + "".join(name)
        + f'<rect class="sweep" x="0" y="{y0 - 14}" width="200" height="{7 * step + 24}" fill="url(#sw)"/>'
        + f'<g class="sub"><text x="{W / 2}" y="268" text-anchor="middle" font-size="27" font-weight="600" fill="{TEXT}">'
        "Generative AI engineer</text>"
        f'<text class="mono" x="{W / 2}" y="303" text-anchor="middle" font-size="16" fill="{MUTED}">'
        f'diffusion <tspan fill="{DIM}">·</tspan> computer vision <tspan fill="{DIM}">·</tspan> '
        f'agentic pipelines <tspan fill="{DIM}">·</tspan> Birmingham, UK</text></g>'
        + f'<rect x="60" y="352" width="{W - 120}" height="3" rx="1.5" fill="{LINE}"/>'
        + f'<rect class="bar" x="60" y="352" width="{W - 120}" height="3" rx="1.5" fill="url(#pb)"/>'
        + f'<text class="mono" x="60" y="381" font-size="13" fill="{DIM}">noise</text>'
        + f'<text class="mono" x="{W - 60}" y="381" text-anchor="end" font-size="13" fill="{DIM}">signal</text>'
        + "</g>"
    )
    return svg(W, H, "Pankaj Kushwaha, generative AI engineer", "".join(css), body, defs)


# ---------------------------------------------------------------- capabilities
def sunset_color(c, r, cols, rows):
    """A tiny sunset: sky, sun, two mountain ridges."""
    x, y = (c + .5) / cols, (r + .5) / rows
    sun = ((x - .62) ** 2 + ((y - .52) * 1.3) ** 2) ** .5
    ridge1 = .66 + .16 * abs(((x * 2.2) % 1) - .5)
    ridge2 = .80 + .10 * abs(((x * 3.1 + .3) % 1) - .5)
    if y > ridge2:
        return "#1B1840"
    if y > ridge1:
        return "#3A2E7A"
    if sun < .17:
        return mix([AMBER, "#FDE68A"], 1 - sun / .17)
    return mix(["#2E1B5E", VIOLET, PINK, "#FDA47A"], y / .75)


def capabilities():
    rnd = random.Random(11)
    W, H, PW, GAP = 1200, 372, 376, 36
    CYC = 8
    css = [
        f".fl{{animation:fl 1.1s steps(2,end) infinite}}@keyframes fl{{0%{{opacity:.85}}50%{{opacity:.35}}100%{{opacity:.85}}}}",
        f".rv{{opacity:0;animation:rv {CYC}s ease infinite both}}"
        "@keyframes rv{0%{opacity:0}5%{opacity:1}78%{opacity:1}84%,100%{opacity:0}}",
        f".scan{{animation:scan 6s linear infinite}}@keyframes scan{{0%{{transform:translateY(0);opacity:0}}5%{{opacity:1}}38%{{transform:translateY(176px);opacity:1}}40%,100%{{transform:translateY(176px);opacity:0}}}}",
        ".box{stroke-dasharray:520;animation:box 6s ease infinite both}"
        "@keyframes box{0%{stroke-dashoffset:520;opacity:1}12%{stroke-dashoffset:0}88%{stroke-dashoffset:0;opacity:1}96%,100%{stroke-dashoffset:0;opacity:0}}",
        ".chip{animation:chip 6s ease infinite both}"
        "@keyframes chip{0%,10%{opacity:0;transform:translateY(4px)}16%,88%{opacity:1;transform:translateY(0)}96%,100%{opacity:0}}",
        ".mask{animation:mask 6s ease infinite both}"
        "@keyframes mask{0%,14%{opacity:0}24%,86%{opacity:.55}96%,100%{opacity:0}}",
        ".node{animation:node 6s ease infinite both}"
        "@keyframes node{0%,100%{stroke:#2A2F4A}4%,14%{stroke:#A78BFA}}",
    ]
    defs = dots_pattern("d2", 18, "#151829")
    parts = []

    # --- panel 1: diffusion
    px = 0
    cols, rows, cs, cg = 12, 9, 18, 2
    gw, gh = cols * (cs + cg) - cg, rows * (cs + cg) - cg
    gx, gy = px + (PW - gw) / 2, 66
    noise_cols = [PINK, VIOLET, CYAN, AMBER, "#2A2E48", "#4B4F70", GREEN]
    g = []
    for r in range(rows):
        for c in range(cols):
            x, y = gx + c * (cs + cg), gy + r * (cs + cg)
            g.append(
                f'<rect class="fl" style="animation-delay:{rnd.uniform(0, 1.1):.2f}s" x="{x}" y="{y}" '
                f'width="{cs}" height="{cs}" rx="3" fill="{rnd.choice(noise_cols)}"/>'
            )
    # reveal in a soft diagonal wave plus jitter, like a denoising schedule
    for r in range(rows):
        for c in range(cols):
            x, y = gx + c * (cs + cg), gy + r * (cs + cg)
            d = .6 + (c + r) / (cols + rows) * 2.2 + rnd.uniform(0, .9)
            g.append(
                f'<rect class="rv" style="animation-delay:{d:.2f}s" x="{x}" y="{y}" '
                f'width="{cs}" height="{cs}" rx="3" fill="{sunset_color(c, r, cols, rows)}"/>'
            )
    parts.append(cap_panel(px, PW, H, "01 / generate", "Diffusion &amp; editing",
                           "conditioning · LoRA · inpainting", "".join(g)))

    # --- panel 2: vision
    px = PW + GAP
    sx, sy, sw, sh = px + 38, 62, PW - 76, 184
    flower = flower_shape(sx + 92, sy + 92, 30, PINK, "#FDE68A")
    leaf = (f'<path d="M{sx + 214} {sy + 150} C {sx + 196} {sy + 96}, {sx + 238} {sy + 52}, {sx + 280} {sy + 44} '
            f'C {sx + 284} {sy + 98}, {sx + 254} {sy + 146}, {sx + 214} {sy + 150} Z" fill="{GREEN}"/>'
            f'<path d="M{sx + 216} {sy + 146} L {sx + 274} {sy + 54}" stroke="#0F5F44" stroke-width="2"/>')
    vis = [
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14" fill="{PANEL}"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="14" fill="url(#d2)"/>',
        flower, leaf,
        f'<g class="mask" style="animation-delay:.2s">{flower_shape(sx + 92, sy + 92, 30, CYAN, CYAN)}</g>',
        f'<rect class="scan" x="{sx + 8}" y="{sy + 4}" width="{sw - 16}" height="2" fill="{CYAN}"/>',
        f'<rect class="box" style="animation-delay:2.3s" x="{sx + 44}" y="{sy + 42}" width="96" height="100" rx="6" fill="none" stroke="{CYAN}" stroke-width="2.2"/>',
        f'<rect class="box" style="animation-delay:2.7s" x="{sx + 192}" y="{sy + 36}" width="100" height="122" rx="6" fill="none" stroke="{AMBER}" stroke-width="2.2"/>',
        chip(sx + 44, sy + 20, "flower 0.97", CYAN, 2.4),
        chip(sx + 192, sy + 14, "leaf 0.94", AMBER, 2.8),
    ]
    parts.append(cap_panel(px, PW, H, "02 / see", "Detection &amp; segmentation",
                           "datasets · detection · pixel-accurate masks", "".join(vis)))

    # --- panel 3: agents
    px = 2 * (PW + GAP)
    ox, oy = px + 18, 70
    nodes = {
        "brief": (ox, oy + 10), "plan": (ox + 98, oy + 10), "tools": (ox + 196, oy + 10),
        "judge": (ox + 196, oy + 112), "result": (ox + 58, oy + 112),
    }
    nw, nh = 80, 40
    ctr = {k: (x + nw / 2, y + nh / 2) for k, (x, y) in nodes.items()}
    a = []
    edge = f'stroke="#2E3352" stroke-width="2" fill="none"'
    a.append(f'<path d="M{ctr["brief"][0] + nw / 2} {ctr["brief"][1]} H{ctr["plan"][0] - nw / 2}" {edge}/>')
    a.append(f'<path d="M{ctr["plan"][0] + nw / 2} {ctr["plan"][1]} H{ctr["tools"][0] - nw / 2}" {edge}/>')
    a.append(f'<path d="M{ctr["tools"][0]} {ctr["tools"][1] + nh / 2} V{ctr["judge"][1] - nh / 2}" {edge}/>')
    a.append(f'<path d="M{ctr["judge"][0] - nw / 2} {ctr["judge"][1]} H{ctr["result"][0] + nw / 2}" {edge}/>')
    retry = (f'M{ctr["judge"][0] + nw / 2} {ctr["judge"][1]} C {ctr["judge"][0] + 78} {ctr["judge"][1]}, '
             f'{ctr["tools"][0] + 78} {ctr["tools"][1]}, {ctr["tools"][0] + nw / 2} {ctr["tools"][1]}')
    a.append(f'<path d="{retry}" stroke="{AMBER}" stroke-opacity=".55" stroke-width="2" stroke-dasharray="5 6" fill="none"/>')
    a.append(f'<text class="mono" x="{ctr["tools"][0] + 64}" y="{(ctr["tools"][1] + ctr["judge"][1]) / 2 + 4}" font-size="12" fill="{AMBER}">retry</text>')
    delays = {"brief": 0, "plan": .55, "tools": 1.1, "judge": 1.7, "result": 4.4}
    for k, (x, y) in nodes.items():
        col = GREEN if k == "result" else TEXT
        a.append(
            f'<rect class="node" style="animation-delay:{delays[k]}s" x="{x}" y="{y}" width="{nw}" height="{nh}" rx="12" '
            f'fill="{PANEL}" stroke="#2A2F4A" stroke-width="1.6"/>'
            f'<text class="mono" x="{x + nw / 2}" y="{y + 25}" text-anchor="middle" font-size="14" fill="{col}">{k}</text>'
        )
    # the travelling token: brief > plan > tools > judge > (retry) tools > judge > result
    b, p, t, j, r = (ctr[k] for k in ("brief", "plan", "tools", "judge", "result"))
    route = (f'M{b[0]} {b[1]} L{p[0]} {p[1]} L{t[0]} {t[1]} L{j[0]} {j[1]} '
             f'C {j[0] + 78} {j[1]}, {t[0] + 78} {t[1]}, {t[0]} {t[1]} L{j[0]} {j[1]} L{r[0]} {r[1]}')
    a.append(
        f'<circle r="6" fill="{CYAN}"><animateMotion dur="6s" repeatCount="indefinite" path="{route}" '
        'keyPoints="0;1;1" keyTimes="0;.8;1" calcMode="linear"/>'
        '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.8;.86;1" dur="6s" repeatCount="indefinite"/></circle>'
    )
    a.append(
        f'<text class="mono" x="{r[0]}" y="{r[1] + 48}" text-anchor="middle" font-size="13" fill="{GREEN}" opacity="0">✓ passes checks'
        '<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.78;.82;.96;1" dur="6s" repeatCount="indefinite"/></text>'
    )
    parts.append(cap_panel(px, PW, H, "03 / reason", "Agentic pipelines",
                           "planning · tool use · self-checking loops", "".join(a)))

    return svg(W, H, "What I work on: diffusion and image editing, detection and segmentation, agentic pipelines",
               "".join(css), "".join(parts), defs)


def cap_panel(px, pw, h, label, title, sub, inner):
    return (
        panel(pw, h, px, 0, 22)
        + f'<text class="mono" x="{px + 26}" y="38" font-size="13" fill="{DIM}">{label}</text>'
        + inner
        + f'<text x="{px + 26}" y="{h - 58}" font-size="21" font-weight="600" fill="{TEXT}">{title}</text>'
        + f'<text class="mono" x="{px + 26}" y="{h - 30}" font-size="13" fill="{MUTED}">{sub}</text>'
    )


def flower_shape(cx, cy, r, petal, centre):
    out = []
    for k in range(5):
        import math
        ang = k * 72 * math.pi / 180 - math.pi / 2
        out.append(f'<circle cx="{cx + math.cos(ang) * r * .62:.1f}" cy="{cy + math.sin(ang) * r * .62:.1f}" r="{r * .5:.1f}" fill="{petal}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .34:.1f}" fill="{centre}"/>')
    return "".join(out)


def chip(x, y, label, color, delay, dur_class="chip"):
    w = len(label) * 7.3 + 16
    return (
        f'<g class="{dur_class}" style="animation-delay:{delay}s"><rect x="{x}" y="{y}" width="{w:.0f}" height="19" rx="5" fill="{color}"/>'
        f'<text class="mono" x="{x + 8}" y="{y + 14}" font-size="12" font-weight="700" fill="{BG}">{label}</text></g>'
    )


# ---------------------------------------------------------------- project cards
def text_block(x, y, lines, size, color, lh, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "".join(
        f'<text{c} x="{x}" y="{y + i * lh}" font-size="{size}" fill="{color}">{l}</text>' for i, l in enumerate(lines)
    )


def card_mallow():
    rnd = random.Random(3)
    W, H, CYC = 1200, 320, 8
    css = [
        f".tile{{transform-box:fill-box;transform-origin:center;animation:tile {CYC}s cubic-bezier(.3,1.4,.5,1) infinite both}}"
        "@keyframes tile{0%{opacity:0;transform:scale(.6)}4%{opacity:1;transform:scale(1)}82%{opacity:1;transform:scale(1)}88%,100%{opacity:0;transform:scale(.9)}}",
        f".bb{{stroke-dasharray:240;animation:bb {CYC}s ease infinite both}}"
        "@keyframes bb{0%{stroke-dashoffset:240}6%,82%{stroke-dashoffset:0;opacity:1}88%,100%{opacity:0}}",
        f".rej{{animation:rej {CYC}s ease infinite both}}"
        "@keyframes rej{0%,30%{opacity:1}36%,82%{opacity:.18}88%,100%{opacity:0}}",
        f".ok{{animation:ok {CYC}s ease infinite both}}"
        "@keyframes ok{0%,22%{opacity:0;transform:scale(.4)}28%,82%{opacity:1;transform:scale(1)}88%,100%{opacity:0}}",
        ".ok{transform-box:fill-box;transform-origin:center}",
        f".exp{{animation:exp {CYC}s ease infinite both}}"
        "@keyframes exp{0%,62%{opacity:.25}68%,86%{opacity:1}92%,100%{opacity:.25}}",
        ".caret{animation:caret 1s steps(1,end) infinite}@keyframes caret{50%{opacity:0}}",
    ]
    defs = dots_pattern("d3", 22) + f'<clipPath id="cm"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
    left = (
        f'<text class="mono" x="56" y="66" font-size="14" fill="{CYAN}">FEATURED  ·  mallow.host</text>'
        f'<text x="54" y="122" font-size="50" font-weight="700" fill="{TEXT}">Mallow</text>'
        f'<text x="56" y="158" font-size="21" fill="{TEXT}">The AI agent for vision datasets</text>'
        + text_block(56, 198, [
            "Describe what your model should learn to see. Mallow",
            "plans the classes, finds real images, has AI review the",
            "labels and exports a dataset that is ready to train.",
        ], 16, MUTED, 24)
        + f'<text class="mono" x="56" y="286" font-size="15" fill="{CYAN}">Try it at mallow.host  →</text>'
    )
    # right: prompt bar, tiles, export chip
    rx = 620
    prompt = '“ripe vs unripe strawberries”'
    right = [
        f'<rect x="{rx}" y="40" width="530" height="44" rx="12" fill="{PANEL}" stroke="{LINE}"/>',
        f'<text class="mono" x="{rx + 16}" y="68" font-size="15" fill="{VIOLET}">›</text>',
        f'<clipPath id="type"><rect x="{rx + 34}" y="48" width="0" height="30">'
        f'<animate attributeName="width" values="0;300;300;0" keyTimes="0;.16;.9;1" dur="{CYC}s" repeatCount="indefinite"/></rect></clipPath>',
        f'<text class="mono" clip-path="url(#type)" x="{rx + 34}" y="68" font-size="15" fill="{TEXT}">{prompt}</text>',
        f'<rect class="caret" x="{rx + 34}" y="54" width="2" height="18" fill="{TEXT}">'
        f'<animate attributeName="x" values="{rx + 34};{rx + 334};{rx + 334};{rx + 34}" keyTimes="0;.16;.9;1" dur="{CYC}s" repeatCount="indefinite"/></rect>',
    ]
    tw, th, gap = 78, 70, 12
    rejected = {3, 8}
    for i in range(12):
        r, c = divmod(i, 6)
        x, y = rx + c * (tw + gap), 104 + r * (th + gap)
        ripe = rnd.random() < .6
        berry = "#EF4444" if ripe else "#84CC16"
        d = 1.4 + i * .11
        bx, by = x + tw / 2 + rnd.uniform(-8, 8), y + th / 2 + 4 + rnd.uniform(-4, 4)
        tile = (
            f'<g class="tile{" rej" if i in rejected else ""}" style="animation-delay:{d:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
            f'<path d="M{bx - 13} {by + 2} Q {bx} {by + 30} {bx + 13} {by + 2} Q {bx} {by - 14} {bx - 13} {by + 2} Z" fill="{berry}"/>'
            f'<path d="M{bx - 7} {by - 8} L {bx} {by - 15} L {bx + 7} {by - 8} Z" fill="#15803D"/>'
            "</g>"
        )
        right.append(tile)
        if i in rejected:
            right.append(
                f'<g class="ok" style="animation-delay:{d:.2f}s"><circle cx="{x + tw - 12}" cy="{y + 12}" r="8" fill="{RED}"/>'
                f'<path d="M{x + tw - 15} {y + 9} l6 6 M{x + tw - 9} {y + 9} l-6 6" stroke="{BG}" stroke-width="2"/></g>'
            )
        else:
            right.append(
                f'<rect class="bb" style="animation-delay:{d + .5:.2f}s" x="{bx - 19}" y="{by - 19}" width="38" height="40" rx="4" '
                f'fill="none" stroke="{CYAN}" stroke-width="1.8"/>'
                f'<g class="ok" style="animation-delay:{d:.2f}s"><circle cx="{x + tw - 12}" cy="{y + 12}" r="8" fill="{GREEN}"/>'
                f'<path d="M{x + tw - 16} {y + 12} l3 3 l5 -6" stroke="{BG}" stroke-width="2" fill="none"/></g>'
            )
    right.append(
        f'<g class="exp"><rect x="{rx}" y="270" width="530" height="34" rx="10" fill="none" stroke="{VIOLET}" stroke-dasharray="4 5"/>'
        f'<text class="mono" x="{rx + 265}" y="292" text-anchor="middle" font-size="14" fill="{TEXT}">'
        f'export  <tspan fill="{VIOLET}">→</tspan>  YOLO  <tspan fill="{DIM}">·</tspan>  COCO</text></g>'
    )
    body = (
        panel(W, H) + f'<g clip-path="url(#cm)"><rect width="{W}" height="{H}" fill="url(#d3)"/>'
        + left + "".join(right) + "</g>"
    )
    return svg(W, H, "Mallow, the AI agent for vision datasets, at mallow.host", "".join(css), body, defs)


def small_card(title_label, title, lines, cta, visual, css, defs, aria):
    W, H = 590, 300
    tx = 268
    body = (
        panel(W, H)
        + f'<g clip-path="url(#sc)"><rect width="{W}" height="{H}" fill="url(#d4)"/>'
        + visual
        + f'<text class="mono" x="{tx}" y="58" font-size="12" fill="{DIM}">{title_label}</text>'
        + f'<text x="{tx - 2}" y="104" font-size="36" font-weight="700" fill="{TEXT}">{title}</text>'
        + text_block(tx, 142, lines, 15, MUTED, 22)
        + f'<text class="mono" x="{tx}" y="266" font-size="14" fill="{CYAN}">{cta}</text>'
        + "</g>"
    )
    defs = dots_pattern("d4", 22) + f'<clipPath id="sc"><rect width="{W}" height="{H}" rx="26"/></clipPath>' + defs
    return svg(W, H, aria, css, body, defs)


def card_mascotty():
    cx, cy = 132, 150
    css = (
        ".bob{animation:bob 3.2s ease-in-out infinite}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}"
        ".shadow{transform-box:fill-box;transform-origin:center;animation:sh 3.2s ease-in-out infinite}"
        "@keyframes sh{0%,100%{transform:scaleX(1);opacity:.5}50%{transform:scaleX(.78);opacity:.28}}"
        ".eye{transform-box:fill-box;transform-origin:center;animation:blink 4.2s infinite}"
        "@keyframes blink{0%,44%,50%,100%{transform:scaleY(1)}47%{transform:scaleY(.1)}}"
        ".look{animation:look 6s ease-in-out infinite}@keyframes look{0%,30%{transform:translateX(0)}38%,58%{transform:translateX(7px)}66%,100%{transform:translateX(0)}}"
        ".spark{transform-box:fill-box;transform-origin:center;animation:sp 2.4s ease-in-out infinite}"
        "@keyframes sp{0%,100%{opacity:0;transform:scale(.4)}50%{opacity:1;transform:scale(1)}}"
    )
    defs = (
        f'<radialGradient id="orb" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#F5F3FF"/>'
        f'<stop offset=".45" stop-color="{VIOLET}"/><stop offset="1" stop-color="#4C1D95"/></radialGradient>'
        f'<radialGradient id="halo" r="50%"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>'
    )
    spark = lambda x, y, d, c: (f'<path class="spark" style="animation-delay:{d}s" d="M{x} {y - 7} L{x + 2} {y - 2} L{x + 7} {y} '
                                f'L{x + 2} {y + 2} L{x} {y + 7} L{x - 2} {y + 2} L{x - 7} {y} L{x - 2} {y - 2} Z" fill="{c}"/>')
    visual = (
        f'<circle cx="{cx}" cy="{cy}" r="120" fill="url(#halo)"/>'
        f'<ellipse class="shadow" cx="{cx}" cy="{cy + 92}" rx="54" ry="9" fill="#000"/>'
        f'<g class="bob"><circle cx="{cx}" cy="{cy}" r="72" fill="url(#orb)"/>'
        f'<ellipse cx="{cx - 26}" cy="{cy - 34}" rx="18" ry="10" fill="#fff" opacity=".55" transform="rotate(-24 {cx - 26} {cy - 34})"/>'
        f'<g class="look"><rect class="eye" x="{cx - 26}" y="{cy - 14}" width="13" height="24" rx="6.5" fill="#1E1B4B"/>'
        f'<rect class="eye" x="{cx + 13}" y="{cy - 14}" width="13" height="24" rx="6.5" fill="#1E1B4B"/>'
        f'<path d="M{cx - 10} {cy + 20} Q {cx} {cy + 30} {cx + 10} {cy + 20}" stroke="#1E1B4B" stroke-width="3.5" fill="none" stroke-linecap="round"/></g>'
        f'<ellipse cx="{cx - 38}" cy="{cy + 14}" rx="9" ry="5" fill="{PINK}" opacity=".55"/>'
        f'<ellipse cx="{cx + 38}" cy="{cy + 14}" rx="9" ry="5" fill="{PINK}" opacity=".55"/></g>'
        + spark(cx + 82, cy - 70, 0, AMBER) + spark(cx - 86, cy - 40, .8, CYAN) + spark(cx + 70, cy + 58, 1.6, PINK)
    )
    return small_card(
        "OPEN SOURCE  ·  MIT", "Mascotty",
        ["3D mascots that give websites and", "AI assistants a face. A React and", "three.js studio, HTML embeds and", "developer docs."],
        "Open the live studio  →", visual, css, defs, "Mascotty, open-source 3D mascots for websites and AI assistants",
    )


def card_greenpoll():
    css = (
        ".box{stroke-dasharray:300;animation:box 6s ease infinite both}"
        "@keyframes box{0%{stroke-dashoffset:300;opacity:1}12%{stroke-dashoffset:0}84%{stroke-dashoffset:0;opacity:1}92%,100%{opacity:0}}"
        ".chip{animation:chip 6s ease infinite both}"
        "@keyframes chip{0%,10%{opacity:0}16%,84%{opacity:1}92%,100%{opacity:0}}"
        ".scan{animation:scan 6s linear infinite}@keyframes scan{0%{transform:translateX(0);opacity:0}4%{opacity:.9}30%{transform:translateX(196px);opacity:.9}32%,100%{transform:translateX(196px);opacity:0}}"
        ".sway{transform-box:fill-box;transform-origin:bottom;animation:sway 4s ease-in-out infinite}"
        "@keyframes sway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}"
    )
    vx, vy, vw, vh = 30, 34, 210, 232
    flowers = [(92, 104, 22, "#F9A8D4", 1.8), (172, 150, 18, "#FDE68A", 2.2), (104, 200, 16, "#C4B5FD", 2.6)]
    v = [f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16" fill="{PANEL}" stroke="{LINE}"/>']
    for (x, y, r, col, d) in flowers:
        v.append(f'<g class="sway"><path d="M{x} {y + r * .6} V {vy + vh - 12}" stroke="#166534" stroke-width="3"/>'
                 f'{flower_shape(x, y, r, col, AMBER)}</g>')
    v.append(f'<rect class="scan" x="{vx + 6}" y="{vy + 8}" width="2" height="{vh - 16}" fill="{CYAN}"/>')
    for (x, y, r, col, d) in flowers:
        s = r * 1.35
        v.append(f'<rect class="box" style="animation-delay:{d}s" x="{x - s}" y="{y - s}" width="{2 * s:.0f}" height="{2 * s:.0f}" rx="5" '
                 f'fill="none" stroke="{CYAN}" stroke-width="2"/>')
        conf = {1.8: "0.96", 2.2: "0.91", 2.6: "0.88"}[d]
        v.append(f'<g class="chip" style="animation-delay:{d}s"><rect x="{x - s}" y="{y - s - 17}" width="40" height="15" rx="4" fill="{CYAN}"/>'
                 f'<text class="mono" x="{x - s + 5}" y="{y - s - 6}" font-size="11" font-weight="700" fill="{BG}">{conf}</text></g>')
    return small_card(
        "RESEARCH  ·  IN PROGRESS", "GreenPoll",
        ["Flower detection for greenhouse", "pollination robots, built to adapt", "to a new crop with only a few", "labelled images."],
        "View the repo  →", "".join(v), css, "", "GreenPoll, flower detection for greenhouse pollination robots",
    )


# ---------------------------------------------------------------- toolkit marquee
def marquee():
    W, H = 1200, 132
    rows = [
        (["Python", "PyTorch", "Diffusers", "Transformers", "OpenCV", "ONNX", "Hugging Face", "LoRA fine-tuning"], 42, 38, VIOLET),
        (["FastAPI", "Django", "LangGraph", "Next.js", "React", "three.js", "PostgreSQL", "Docker", "AWS", "Azure"], 90, 46, CYAN),
    ]
    css, body = [], []
    for k, (items, y, dur, accent) in enumerate(rows):
        pills, x = [], 0
        while True:
            for name in items:
                w = len(name) * 9.1 + 44
                pills.append((x, w, name))
                x += w + 14
            if x > W + 200:
                break
        span = x
        g = []
        for off in (0, span):
            for (px, w, name) in pills:
                g.append(
                    f'<g transform="translate({px + off:.1f} {y})"><rect width="{w:.1f}" height="34" rx="17" fill="{PANEL}" stroke="{LINE}"/>'
                    f'<circle cx="18" cy="17" r="4" fill="{accent}"/>'
                    f'<text class="mono" x="31" y="22" font-size="15" fill="{TEXT}">{name}</text></g>'
                )
        direction = (f"0%{{transform:translateX(0)}}100%{{transform:translateX(-{span:.1f}px)}}" if k == 0
                     else f"0%{{transform:translateX(-{span:.1f}px)}}100%{{transform:translateX(0)}}")
        css.append(f"@keyframes m{k}{{{direction}}}.m{k}{{animation:m{k} {dur}s linear infinite}}")
        body.append(f'<g class="m{k}">{"".join(g)}</g>')
    defs = (
        '<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".08" stop-color="#fff"/><stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>'
    )
    return svg(W, H, "Toolkit: Python, PyTorch, Diffusers, Transformers, OpenCV, ONNX, Hugging Face, FastAPI, Django, LangGraph, "
               "Next.js, React, three.js, PostgreSQL, Docker, AWS, Azure",
               "".join(css), panel(W, H) + f'<g mask="url(#mk)">{"".join(body)}</g>', defs)


# ---------------------------------------------------------------- contact buttons
def button(label, glyph, accent):
    W, H = 250, 56
    defs = (f'<linearGradient id="bd" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{VIOLET}"/>'
            f'<stop offset="1" stop-color="{CYAN}"/></linearGradient>')
    body = (
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="{BG}" stroke="url(#bd)" stroke-width="1.6"/>'
        f'<text x="30" y="35" text-anchor="middle" font-size="18" fill="{accent}">{glyph}</text>'
        f'<text class="mono" x="52" y="34" font-size="16" fill="{TEXT}">{label}</text>'
        f'<text class="mono" x="{W - 24}" y="34" text-anchor="end" font-size="16" fill="{accent}">→</text>'
    )
    return svg(W, H, label, "", body, defs)


if __name__ == "__main__":
    files = {
        "hero.svg": hero(),
        "capabilities.svg": capabilities(),
        "card-mallow.svg": card_mallow(),
        "card-mascotty.svg": card_mascotty(),
        "card-greenpoll.svg": card_greenpoll(),
        "toolkit.svg": marquee(),
        "btn-email.svg": button("Email me", "✉", PINK),
        "btn-linkedin.svg": button("LinkedIn", "in", CYAN),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name:22s} {len(content) / 1024:6.1f} KB")
