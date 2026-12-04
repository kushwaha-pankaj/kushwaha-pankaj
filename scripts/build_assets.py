"""Draws the animated SVGs for the profile README.

    ../.pdf-venv/bin/python scripts/build_assets.py      (needs fontTools + Pillow)

Intros play once when the page loads; ambient motion (aurora, badges,
tickers, demos) loops.
"""

import math
import random

from kit import (AMBER, BG, BRAND, CREAM, CYAN, DIM, GREEN, HERE, INK, LINE, LINE2, MUTED, PANEL, PANEL2, PINK, RED,
                 TEXT, VIOLET, aurora, blink_keyframes, colour_noise, esc, gradient, grain_pattern, measure,
                 png_logo, star, svg, svg_logo, t, wrap)

OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)
W, PAD = 1200, 56
PCX, PCY, PR = 966, 334, 118   # hero portrait

RISE = ("@keyframes rise{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}"
        ".rise{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}"
        "@keyframes draw{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
        ".draw{transform-box:fill-box;transform-origin:left;animation:draw 1.4s cubic-bezier(.6,0,.2,1) both}"
        "@keyframes pulse{0%{transform:scale(1);opacity:.7}100%{transform:scale(3.2);opacity:0}}"
        ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-out infinite}")


def card(w, h, cid, fill=BG, r=28):
    clip = f'<clipPath id="{cid}"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'
    rect = f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="{fill}" stroke="{LINE}"/>'
    return clip, rect


def pill(x, y, label, cls, size, color, stroke=LINE2, fill="none", ls=2, padx=16, h=34, extra=""):
    w = measure(label, cls, size, ls) + 2 * padx - ls
    return (f'<g{extra}><rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}"/>'
            + t(x + padx, y + h / 2 + size * .36, label, cls, size, color, ls=ls) + "</g>"), w


# =================================================================== hero
def hero():
    H = 660
    clip, frame = card(W, H, "hc")
    ad, ab, ac = aurora(W, H, [(250, 170, 440, VIOLET, .45, 70, 40, 18), (1000, 560, 400, CYAN, .30, -60, -30, 22),
                               (760, 60, 320, PINK, .26, -50, 40, 16)])
    css = [RISE, ac]

    # top bar
    lab, lab2 = "PANKAJ KUSHWAHA", "/  PORTFOLIO 2026"
    top = t(PAD, 70, lab, "mb", 15, TEXT, ls=2.4) + t(PAD + measure(lab, "mb", 15, 2.4) + 12, 70, lab2, "m", 15, DIM, ls=2.4)
    loc = "BASED IN BIRMINGHAM, UK"
    lw = measure(loc, "m", 15, 2.4)
    top += t(W - PAD, 70, loc, "m", 15, MUTED, "end", 2.4)
    top += (f'<circle class="pulse" cx="{W - PAD - lw - 14}" cy="65" r="5" fill="{GREEN}"/>'
            f'<circle cx="{W - PAD - lw - 14}" cy="65" r="5" fill="{GREEN}"/>')
    top += f'<rect class="draw" x="{PAD}" y="98" width="{W - 2 * PAD}" height="1" fill="{LINE2}"/>'

    # the name: rises in, then denoises out of displacement noise
    avail = PCX - PR - 56 - 30 - PAD
    ls_k = -0.035
    unit = max(measure(w, "d", 1) + ls_k * len(w) for w in ("Pankaj", "Kushwaha"))
    size = min(176, avail / unit)
    ls = ls_k * size
    b1 = 136 + size * .70
    b2 = b1 + size * .96
    name = ""
    for i, (word, base) in enumerate((("Pankaj", b1), ("Kushwaha", b2))):
        name += (f'<g clip-path="url(#nl{i})"><g class="rise" style="animation-delay:{.25 + i * .14:.2f}s;animation-duration:1.3s">'
                 + t(PAD - 6, base, word, "d", round(size), TEXT, ls=round(ls, 2)) + "</g></g>")
    name_defs = "".join(
        f'<clipPath id="nl{i}"><rect x="0" y="{base - size * .9:.0f}" width="{W}" height="{size * 1.15:.0f}"/></clipPath>'
        for i, base in enumerate((b1, b2)))
    name_defs += ('<filter id="dn" x="-10%" y="-20%" width="120%" height="140%">'
                  '<feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="7"/>'
                  '<feDisplacementMap in="SourceGraphic" scale="0" xChannelSelector="R" yChannelSelector="G">'
                  '<animate attributeName="scale" values="160;0" keySplines=".2 .8 .2 1" calcMode="spline" dur="2.4s" fill="freeze"/>'
                  '<animate attributeName="scale" begin="4s" dur="11s" repeatCount="indefinite" '
                  'values="0;0;26;0;0" keyTimes="0;.88;.91;.95;1"/></feDisplacementMap></filter>')

    # serif line with flowing colour
    sy = b2 + 92
    shine = ('<linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="700" y2="0" spreadMethod="reflect">'
             f'<stop offset="0" stop-color="{TEXT}"/><stop offset=".35" stop-color="{VIOLET}"/>'
             f'<stop offset=".65" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/>'
             '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="1400 0" dur="9s" repeatCount="indefinite"/>'
             '</linearGradient>')
    role = (f'<g class="rise" style="animation-delay:.9s">'
            + t(PAD - 2, sy, "Generative AI engineer", "s", 64, "url(#shine)") + "</g>")
    tags, x = "", PAD
    for i, tag in enumerate(("DIFFUSION", "COMPUTER VISION", "AGENTIC SYSTEMS")):
        p, w = pill(x, sy + 30, tag, "m", 14, MUTED, extra=f' class="rise" style="animation-delay:{1.15 + i * .12:.2f}s"')
        tags += p
        x += w + 12

    # portrait: sampled out of colour noise, then a face detector finds me
    cx, cy, pr = PCX, PCY, PR
    r, orbit = pr + 26, pr + 56
    ring_text = "DIFFUSION • COMPUTER VISION • AGENTS • " * 2
    k = 2 * pr / 320  # portrait.jpg is 320 px square

    def P(px, py):
        return cx - pr + px * k, cy - pr + py * k

    fx0, fy0 = P(110, 88)
    fx1, fy1 = P(238, 252)
    L = 16
    corners = "".join(
        f'<path d="M{x} {y + sy * L} V{y} H{x + sx * L}" stroke="{CYAN}" stroke-width="3" fill="none" stroke-linecap="round"/>'
        for x, y, sx, sy in ((fx0, fy0, 1, 1), (fx1, fy0, -1, 1), (fx0, fy1, 1, -1), (fx1, fy1, -1, -1)))
    marks = "".join(f'<circle cx="{P(a, b)[0]:.1f}" cy="{P(a, b)[1]:.1f}" r="3" fill="{CYAN}" stroke="{BG}" stroke-width="1"/>'
                    for a, b in ((160, 142), (212, 142), (186, 180), (186, 210)))
    css.append(
        ".pn{animation:pnin 2.6s cubic-bezier(.3,.6,.2,1) forwards,pnl 12s 5s linear infinite}"
        "@keyframes pnin{0%,15%{opacity:1}100%{opacity:0}}"
        "@keyframes pnl{0%,88%{opacity:0}91%{opacity:.75}95%,100%{opacity:0}}"
        ".fd{opacity:0;animation:fd 12s 3s ease infinite}"
        "@keyframes fd{0%{opacity:0;transform:scale(1.25)}6%,70%{opacity:1;transform:scale(1)}76%,100%{opacity:0;transform:scale(1)}}"
        ".fd{transform-box:fill-box;transform-origin:center}"
        ".fl{opacity:0;animation:fl 12s 3.4s ease infinite}@keyframes fl{0%{opacity:0}6%,68%{opacity:1}74%,100%{opacity:0}}")
    face_chip = chip(fx0, fy0 - 32, "pankaj  0.99", CYAN)
    badge = (f'<g class="rise" style="animation-delay:.6s">'
             f'<circle cx="{cx}" cy="{cy}" r="{orbit}" fill="none" stroke="{LINE2}" stroke-dasharray="2 9">'
             f'<animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="80s" repeatCount="indefinite"/></circle>'
             f'<path id="ring" fill="none" d="M{cx - r} {cy} a{r} {r} 0 1 1 {2 * r} 0 a{r} {r} 0 1 1 {-2 * r} 0"/>'
             f'<g><text class="mb" font-size="13" fill="{MUTED}">'
             f'<textPath href="#ring" textLength="{2 * math.pi * r - 4:.1f}" lengthAdjust="spacing">{ring_text}</textPath></text>'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="36s" repeatCount="indefinite"/></g>'
             f'<circle cx="{cx}" cy="{cy}" r="{pr + 5}" fill="none" stroke="url(#brand)" stroke-width="2"/>'
             f'<g clip-path="url(#pc)"><rect x="{cx - pr}" y="{cy - pr}" width="{2 * pr}" height="{2 * pr}" fill="{PANEL2}"/>'
             f'<g filter="url(#pz)">' + png_logo("portrait.jpg", cx - pr, cy - pr, 2 * pr) + "</g>"
             + colour_noise(cx - pr, cy - pr, 2 * pr, 2 * pr, 6, 21, "pn") + "</g>"
             f'<g class="fd">{corners}</g><g class="fl">{marks}{face_chip}</g>'
             f'<g>{star(0, 0, 13, "url(#brand)")}<animateMotion dur="22s" repeatCount="indefinite" '
             f'path="M{cx} {cy - orbit} a{orbit} {orbit} 0 1 1 -.1 0"/></g>'
             "</g>")
    portrait_defs = (f'<clipPath id="pc"><circle cx="{cx}" cy="{cy}" r="{pr}"/></clipPath>'
                     '<filter id="pz" x="0" y="0" width="100%" height="100%">'
                     '<feTurbulence type="fractalNoise" baseFrequency=".06" numOctaves="2" seed="5"/>'
                     '<feDisplacementMap in="SourceGraphic" scale="0" xChannelSelector="R" yChannelSelector="G">'
                     '<animate attributeName="scale" values="90;0" keySplines=".3 .7 .2 1" calcMode="spline" dur="2.8s" fill="freeze"/>'
                     '<animate attributeName="scale" begin="5s" dur="12s" repeatCount="indefinite" '
                     'values="0;0;40;0;0" keyTimes="0;.88;.91;.95;1"/></feDisplacementMap></filter>')

    # ticker
    ty = H - 84
    items = ["Diffusion", "LoRA adapters", "Inpainting", "Multi-view generation", "Object detection",
             "Segmentation", "Virtual try-on", "Agentic pipelines", "3D reconstruction"]
    seq, x = [], 0
    while x < 2 * W:
        for it in items:
            seq.append(t(x, ty + 51, it, "dm", 26, MUTED))
            x += measure(it, "dm", 26) + 30
            seq.append(star(x, ty + 42, 9, "url(#brand)"))
            x += 30
    span = x
    tick = "".join(seq)
    css.append(f"@keyframes tk{{from{{transform:translateX(0)}}to{{transform:translateX(-{span / 2:.1f}px)}}}}"
               f".tk{{animation:tk 70s linear infinite}}")
    # span covers two copies only if we repeat once more
    ticker = (f'<rect x="0" y="{ty}" width="{W}" height="84" fill="{PANEL}" fill-opacity=".75"/>'
              f'<rect x="0" y="{ty}" width="{W}" height="1" fill="{LINE2}"/>'
              f'<g class="tk">{tick}<g transform="translate({span:.1f} 0)">{tick}</g></g>')
    css[-1] = (f"@keyframes tk{{from{{transform:translateX(0)}}to{{transform:translateX(-{span:.1f}px)}}}}"
               f".tk{{animation:tk 90s linear infinite}}")

    defs = clip + ad + name_defs + portrait_defs + shine + BRAND + grain_pattern()
    body = (frame + f'<g clip-path="url(#hc)">{ab}'
            + top + f'<g filter="url(#dn)">{name}</g>' + role + tags + badge + ticker
            + f'<rect width="{W}" height="{H}" fill="url(#grain)"/></g>')
    return svg(W, H, "Pankaj Kushwaha, generative AI engineer", "".join(css), body, defs, ("d", "dm", "s", "m", "mb"))


# =================================================================== intro
def intro():
    clip, _ = card(W, 10, "ic")
    x0, width = 300, W - 300 - PAD
    tokens = [("I build image pipelines that hold up in production:", "dm"), ("diffusion models that", "dm"),
              ("generate,", "s"), ("vision models that", "dm"), ("see to the pixel,", "s"),
              ("and agents that", "dm"), ("check their own work.", "s")]
    sizes = {"dm": 38, "s": 46}
    lh = 54
    words = [(w, c) for txt, c in tokens for w in txt.split()]
    space = measure(" ", "dm", 38)
    lines, cur, cw = [], [], 0
    for w, c in words:
        ww = measure(w, c, sizes[c])
        if cur and cw + space + ww > width:
            lines.append(cur)
            cur, cw = [], 0
        cur.append((w, c, ww))
        cw += (space if len(cur) > 1 else 0) + ww
    lines.append(cur)
    y = 108
    out, k = [], 0
    for line in lines:
        x = x0
        for (w, c, ww) in line:
            fill = "url(#brandT)" if c == "s" else TEXT
            out.append(f'<g class="rise" style="animation-delay:{.15 + k * .045:.2f}s">'
                       + t(x, y, w, c, sizes[c], fill) + "</g>")
            x += ww + space
            k += 1
        y += lh
    statement_end = y - lh
    facts = [("PREVIOUSLY", "Agentic AI assistants, LLM fine-tuning and four years of Django backends."),
             ("STUDIED", "BSc Data Science and AI, First Class, University of East London."),
             ("RECOGNITION", "BCS London Central Branch Prize. Top 10 final-year project out of 398.")]
    fy = statement_end + 62
    colw = (width - 2 * 32) / 3
    fact_svg = f'<rect class="draw" style="animation-delay:.6s" x="{x0}" y="{fy - 28}" width="{width}" height="1" fill="{LINE2}"/>'
    maxl = 0
    for i, (lab, txt) in enumerate(facts):
        fx = x0 + i * (colw + 32)
        ls = wrap(txt, "b", 18, colw)
        maxl = max(maxl, len(ls))
        fact_svg += f'<g class="rise" style="animation-delay:{1 + i * .12:.2f}s">' + t(fx, fy + 6, lab, "m", 13, DIM, ls=2.2)
        fact_svg += "".join(t(fx, fy + 38 + j * 27, l, "b", 18, MUTED) for j, l in enumerate(ls)) + "</g>"
    H = int(fy + 38 + (maxl - 1) * 27 + 52)
    clip, frame = card(W, H, "ic")
    label = (t(PAD, 96, "(00)", "m", 15, DIM) + t(PAD, 122, "ABOUT", "mb", 15, TEXT, ls=2.4)
             + star(PAD + 8, 160, 8, "url(#brand)"))
    defs = clip + BRAND + gradient("brandT", [(0, PINK), (.5, VIOLET), (1, CYAN)], extra=' gradientUnits="userSpaceOnUse" x1="300" x2="1144"').replace('x1="0" y1="0" x2="1" y2="0" gradientUnits', 'y1="0" y2="0" gradientUnits')
    ad, ab, ac = aurora(W, H, [(1100, 40, 320, VIOLET, .22, -60, 30, 20)], "ia")
    body = frame + f'<g clip-path="url(#ic)">{ab}{label}{"".join(out)}{fact_svg}</g>'
    return svg(W, H, "I build image pipelines that hold up in production: diffusion models that generate, vision models "
               "that see to the pixel, and agents that check their own work.", RISE + ac, body, defs + ad, ("dm", "s", "b", "m", "mb"))


# =================================================================== section headers
def header(num, plain, accent, label, theme):
    H = 150
    if theme == "dark":
        ink, mute, line = "#F0F3F6", "#9198A1", "#30363D"
    else:
        ink, mute, line = "#1F2328", "#59636E", "#D1D9E0"
    size = 60
    pw = measure(plain + " ", "d", size, -1.5)
    css = RISE + ("@keyframes gl{0%{transform:translateX(-160px)}100%{transform:translateX(1360px)}}"
                  ".gl{animation:gl 7s cubic-bezier(.6,0,.4,1) infinite}")
    body = (
        f'<g class="rise">' + t(2, 58, f"({num})", "m", 16, mute, ls=1) + "</g>"
        + f'<clipPath id="hl"><rect y="40" width="{W}" height="100"/></clipPath>'
        + f'<g clip-path="url(#hl)"><g class="rise" style="animation-delay:.1s;animation-duration:1.1s">'
        + t(0, 122, plain, "d", size, ink, ls=-1.5) + t(pw, 122, accent, "s", size + 10, "url(#brand)") + "</g></g>"
        + f'<g class="rise" style="animation-delay:.3s">' + t(W, 118, label, "m", 14, mute, "end", 2.4) + "</g>"
        + f'<rect class="draw" style="animation-delay:.2s" y="145" width="{W}" height="1" fill="{line}"/>'
        + f'<rect class="gl" y="144" width="140" height="3" rx="1.5" fill="url(#brand)"/>'
    )
    return svg(W, H, f"{plain} {accent}", css, body, BRAND, ("d", "s", "m"))


def subheader(plain, accent, label, theme):
    H = 116
    if theme == "dark":
        ink, mute, line = "#F0F3F6", "#9198A1", "#30363D"
    else:
        ink, mute, line = "#1F2328", "#59636E", "#D1D9E0"
    pw = measure(plain + " ", "d", 38, -1)
    body = (f'<g class="rise">' + t(0, 76, plain, "d", 38, ink, ls=-1) + t(pw, 76, accent, "s", 46, "url(#brand)") + "</g>"
            + f'<g class="rise" style="animation-delay:.2s">' + t(W, 74, label, "m", 13, mute, "end", 2.2) + "</g>"
            + f'<path d="M0 104 H{W}" stroke="{line}" stroke-dasharray="3 7"/>')
    return svg(W, H, f"{plain} {accent}", RISE, body, BRAND, ("d", "s", "m"))


# =================================================================== fun facts
FACTS = [
    "I don't watch sci-fi movies for entertainment. I watch them for startup ideas.",
    "I can explain neural networks, transformers and gradient descent, but I still turn the USB cable three times "
    "before plugging it in correctly.",
    "My side projects have side projects. Some of them are now competing for my attention like divorced parents.",
]


def icon_ufo(cx, cy):
    css = (".ufo{animation:ufo 3s ease-in-out infinite}@keyframes ufo{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
           ".beam{animation:beam 4s ease-in-out infinite}@keyframes beam{0%,15%{opacity:0}30%,80%{opacity:1}95%,100%{opacity:0}}"
           ".idea{animation:idea 4s ease-in-out infinite}@keyframes idea{0%,25%{opacity:0;transform:translateY(18px)}55%,80%{opacity:1;transform:translateY(0)}95%,100%{opacity:0;transform:translateY(-6px)}}"
           ".lt{animation:lt .9s steps(2,end) infinite}")
    body = (f'<path class="beam" d="M{cx - 9} {cy - 10} L{cx + 9} {cy - 10} L{cx + 26} {cy + 34} L{cx - 26} {cy + 34} Z" fill="url(#beamg)"/>'
            f'<g class="idea"><circle cx="{cx}" cy="{cy + 12}" r="9" fill="{AMBER}"/><rect x="{cx - 4.5}" y="{cy + 20}" width="9" height="6" rx="1.5" fill="{MUTED}"/>'
            f'<path d="M{cx - 15} {cy + 5} l-5 -3 M{cx + 15} {cy + 5} l5 -3 M{cx} {cy - 3} v-5" stroke="{AMBER}" stroke-width="2" stroke-linecap="round"/></g>'
            f'<g class="ufo"><ellipse cx="{cx}" cy="{cy - 20}" rx="12" ry="10" fill="{CYAN}" fill-opacity=".85"/>'
            f'<ellipse cx="{cx}" cy="{cy - 12}" rx="30" ry="9" fill="{VIOLET}"/>'
            + "".join(f'<circle class="lt" style="animation-delay:{k * .3:.1f}s" cx="{cx - 18 + k * 18}" cy="{cy - 12}" r="2.6" fill="{AMBER}"/>' for k in range(3))
            + "</g>")
    defs = (f'<linearGradient id="beamg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity=".55"/>'
            f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>')
    return css, defs, body


def icon_usb(cx, cy):
    C = 6
    css = (f".plug{{animation:plug {C}s ease-in-out infinite}}"
           "@keyframes plug{0%{transform:translateX(0)}9%{transform:translateX(15px)}13%{transform:translateX(13px)}18%{transform:translateX(0)}"
           "27%{transform:translateX(15px)}31%{transform:translateX(13px)}36%{transform:translateX(0)}"
           "45%{transform:translateX(15px)}49%{transform:translateX(13px)}54%{transform:translateX(0)}"
           "64%,90%{transform:translateX(22px)}100%{transform:translateX(0)}}"
           f".flip{{transform-box:fill-box;transform-origin:center;animation:flip {C}s ease-in-out infinite}}"
           "@keyframes flip{0%,18%{transform:scaleY(1)}23%,36%{transform:scaleY(-1)}41%,54%{transform:scaleY(1)}59%,100%{transform:scaleY(-1)}}"
           f".nope{{animation:nope {C}s ease infinite}}@keyframes nope{{0%,9%{{opacity:0}}10%,16%{{opacity:1}}17%,27%{{opacity:0}}28%,34%{{opacity:1}}35%,45%{{opacity:0}}46%,52%{{opacity:1}}53%,100%{{opacity:0}}}}"
           f".yes{{animation:yes {C}s ease infinite}}@keyframes yes{{0%,64%{{opacity:0}}68%,90%{{opacity:1}}96%,100%{{opacity:0}}}}")
    px = cx + 14
    body = (f'<rect x="{px}" y="{cy - 14}" width="20" height="28" rx="4" fill="{LINE2}"/>'
            f'<rect x="{px + 3}" y="{cy - 10}" width="17" height="20" rx="2" fill="{BG}"/>'
            f'<rect x="{px + 3}" y="{cy - 10}" width="17" height="8" fill="{DIM}"/>'
            f'<g class="plug"><path d="M{cx - 48} {cy} H{cx - 24}" stroke="{MUTED}" stroke-width="5" stroke-linecap="round"/>'
            f'<g class="flip"><rect x="{cx - 26}" y="{cy - 10}" width="22" height="20" rx="4" fill="{VIOLET}"/>'
            f'<rect x="{cx - 5}" y="{cy - 7}" width="16" height="14" rx="1.5" fill="#D7DAE8"/>'
            f'<rect x="{cx - 2}" y="{cy - 5}" width="11" height="5" fill="{BG}"/></g></g>'
            f'<g class="nope"><circle cx="{cx + 30}" cy="{cy - 28}" r="9" fill="{RED}"/><path d="M{cx + 26} {cy - 32} l8 8 M{cx + 34} {cy - 32} l-8 8" stroke="{BG}" stroke-width="2.2"/></g>'
            f'<g class="yes"><circle cx="{cx + 30}" cy="{cy - 28}" r="9" fill="{GREEN}"/><path d="M{cx + 25} {cy - 28} l3.5 3.5 l6 -7" stroke="{BG}" stroke-width="2.2" fill="none"/></g>')
    return css, "", body


def icon_family(cx, cy):
    C = 4
    l, r, ky = (cx - 26, cy - 16), (cx + 26, cy - 16), cy + 22
    vals = f"{cx - 14};{cx + 14};{cx - 14}"
    css = (".tug{animation:tug 4s ease-in-out infinite}@keyframes tug{0%,100%{transform:translateX(-14px)}50%{transform:translateX(14px)}}"
           ".pl{transform-box:fill-box;transform-origin:center;animation:pl 4s ease-in-out infinite}@keyframes pl{0%,100%{transform:scale(1.18)}50%{transform:scale(1)}}"
           ".pr{transform-box:fill-box;transform-origin:center;animation:pr 4s ease-in-out infinite}@keyframes pr{0%,100%{transform:scale(1)}50%{transform:scale(1.18)}}"
           ".sp{transform-box:fill-box;transform-origin:center;animation:sp 2s ease-in-out infinite}@keyframes sp{0%,100%{opacity:.3;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}")
    body = (f'<path d="M{cx} {cy - 40} L{l[0]} {l[1]} M{cx} {cy - 40} L{r[0]} {r[1]}" stroke="{LINE2}" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy - 40}" r="6" fill="{DIM}"/>'
            + "".join(f'<line x1="{p[0]}" y1="{p[1]}" x2="{cx - 14}" y2="{ky}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="3 3">'
                      f'<animate attributeName="x2" values="{vals}" dur="{C}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/></line>'
                      for p in (l, r))
            + f'<circle class="pl" cx="{l[0]}" cy="{l[1]}" r="9" fill="{PINK}"/><circle class="pr" cx="{r[0]}" cy="{r[1]}" r="9" fill="{CYAN}"/>'
            + f'<g class="tug"><circle cx="{cx}" cy="{ky}" r="8" fill="{AMBER}"/></g>'
            + star(cx + 30, cy + 26, 5, VIOLET, "sp") + star(cx - 32, cy + 30, 4, VIOLET, "sp", ' style="animation-delay:1s"'))
    return css, "", body


def fun_facts():
    rows_y0, rh, gap = 150, 132, 16
    H = rows_y0 + 3 * rh + 2 * gap + 72
    clip, frame = card(W, H, "ff")
    css = [RISE, ".cur{animation:cur 1s steps(1,end) infinite}@keyframes cur{50%{opacity:0}}"]
    defs = [clip, BRAND, grain_pattern()]
    out = []
    # window chrome
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        out.append(f'<circle cx="{PAD + k * 20}" cy="36" r="6" fill="{col}" opacity=".85"/>')
    out.append(t(W / 2, 41, "pankaj  —  python 3.12", "m", 14, DIM, "middle"))
    out.append(f'<rect x="0" y="70" width="{W}" height="1" fill="{LINE2}"/>')
    # typed command
    cmd = "pankaj.fun_facts()"
    cw = measure(cmd, "mb", 24)
    px = PAD + measure(">>> ", "mb", 24)
    out.append(t(PAD, 118, ">>>", "mb", 24, VIOLET))
    out.append(f'<clipPath id="cmd"><rect x="{px}" y="90" width="0" height="40">'
               f'<animate attributeName="width" values="0;{cw + 4:.0f}" dur="1.1s" begin=".3s" fill="freeze"/></rect></clipPath>')
    out.append(f'<g clip-path="url(#cmd)">' + t(px, 118, cmd, "mb", 24, TEXT) + "</g>")
    out.append(t(W - PAD, 118, "3 results", "m", 14, DIM, "end", 1.5))
    icons = [icon_ufo, icon_usb, icon_family]
    cols = [PINK, VIOLET, CYAN]
    tx = PAD + 136
    for k, (fact, fn, col) in enumerate(zip(FACTS, icons, cols)):
        ry = rows_y0 + k * (rh + gap)
        icss, idefs, ibody = fn(PAD + 16 + 52, ry + rh / 2)
        css.append(icss)
        defs.append(idefs)
        lines = wrap(fact, "b", 21, W - 2 * PAD - 136 - 36)
        ty = ry + 50 + (2 - len(lines)) * 14
        out.append(
            f'<g class="rise" style="animation-delay:{1.4 + k * .25:.2f}s">'
            f'<rect x="{PAD}" y="{ry}" width="{W - 2 * PAD}" height="{rh}" rx="20" fill="{PANEL}" stroke="{LINE2}"/>'
            f'<rect x="{PAD + 16}" y="{ry + 16}" width="104" height="{rh - 32}" rx="16" fill="{PANEL2}" stroke="{LINE2}"/>'
            + ibody
            + t(tx, ty, f"FACT_0{k + 1}", "mb", 14, col, ls=2.4)
            + "".join(t(tx, ty + 34 + j * 30, l, "b", 21, TEXT) for j, l in enumerate(lines))
            + "</g>")
    by = H - 34
    out.append(t(PAD, by, ">>>", "mb", 24, VIOLET) + f'<rect class="cur" x="{px}" y="{by - 21}" width="12" height="26" fill="{TEXT}"/>')
    ad, ab, ac = aurora(W, H, [(1120, 60, 300, VIOLET, .2, -40, 30, 18), (80, H, 280, CYAN, .14, 40, -30, 21)], "fa")
    css.append(ac)
    body = frame + f'<g clip-path="url(#ff)">{ab}{"".join(out)}<rect width="{W}" height="{H}" fill="url(#grain)"/></g>'
    return svg(W, H, "pankaj.fun_facts(): " + " ".join(f"Fact {i + 1}: {f}" for i, f in enumerate(FACTS)),
               "".join(css), body, "".join(defs) + ad, ("b", "m", "mb"))


# =================================================================== earlier experiments
TILE_W, TILE_H = 384, 452


def archive_tile(cid, meta, title, desc, visual, css, defs, aria):
    clip, frame = card(TILE_W, TILE_H, cid, r=24)
    vx, vy, vw, vh = 20, 20, TILE_W - 40, 232
    lines = wrap(desc, "b", 17, TILE_W - 56)
    body = (
        frame + f'<g clip-path="url(#{cid})">'
        f'<clipPath id="{cid}v"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="16"/></clipPath>'
        f'<g clip-path="url(#{cid}v)"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{PANEL2}"/>{visual(vx, vy, vw, vh)}'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#grain)"/></g>'
        f'<rect x="{vx + .5}" y="{vy + .5}" width="{vw - 1}" height="{vh - 1}" rx="16" fill="none" stroke="{LINE2}"/>'
        + f'<g class="rise" style="animation-delay:.1s">' + t(28, 292, meta, "m", 12, DIM, ls=2) + "</g>"
        + f'<g class="rise" style="animation-delay:.18s">' + t(27, 332, title, "d", 27, TEXT, ls=-.6) + "</g>"
        + f'<g class="rise" style="animation-delay:.26s">' + "".join(t(28, 364 + j * 25, l, "b", 17, MUTED) for j, l in enumerate(lines)) + "</g>"
        + f'<g class="rise" style="animation-delay:.34s">' + t(28, TILE_H - 26, "View the repo  ↗", "dm", 17, CYAN) + "</g>"
        + "</g>")
    return svg(TILE_W, TILE_H, aria, RISE + css, body, clip + defs + grain_pattern(), ("d", "dm", "b", "m", "mb"))


def tile_dog():
    C = 7
    preds = [("golden retriever", .91, CYAN), ("labrador", .06, VIOLET), ("beagle", .03, VIOLET)]
    css = ".deye{transform-box:fill-box;transform-origin:center;animation:deye 4s infinite}@keyframes deye{0%,45%,50%,100%{transform:scaleY(1)}47%{transform:scaleY(.1)}}"
    css += ".tail{transform-box:fill-box;transform-origin:center;animation:tilt 3s ease-in-out infinite}@keyframes tilt{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}"
    for k, (_, v, _c) in enumerate(preds):
        css += (f".pb{k}{{transform-box:fill-box;transform-origin:left;animation:pb{k} {C}s cubic-bezier(.2,.8,.2,1) infinite both;animation-delay:{.6 + k * .15:.2f}s}}"
                f"@keyframes pb{k}{{0%{{transform:scaleX(0)}}18%,85%{{transform:scaleX(1)}}95%,100%{{transform:scaleX(0)}}}}")
    css += (f".top{{animation:top {C}s ease infinite both}}@keyframes top{{0%,20%{{opacity:0;transform:translateY(4px)}}26%,85%{{opacity:1;transform:none}}95%,100%{{opacity:0}}}}"
            f".dbx{{stroke-dasharray:420;animation:dbx {C}s ease infinite both}}@keyframes dbx{{0%{{stroke-dashoffset:420}}14%,85%{{stroke-dashoffset:0;opacity:1}}95%,100%{{opacity:0}}}}")

    def visual(x, y, w, h):
        cx, cy = x + 76, y + 122
        dog = (f'<g class="tail">'
               f'<ellipse cx="{cx - 40}" cy="{cy - 4}" rx="17" ry="36" transform="rotate(18 {cx - 40} {cy - 4})" fill="#A8682A"/>'
               f'<ellipse cx="{cx + 40}" cy="{cy - 4}" rx="17" ry="36" transform="rotate(-18 {cx + 40} {cy - 4})" fill="#A8682A"/>'
               f'<circle cx="{cx}" cy="{cy - 6}" r="44" fill="#E2A75E"/>'
               f'<ellipse cx="{cx}" cy="{cy + 16}" rx="25" ry="19" fill="#F6D9AE"/>'
               f'<ellipse cx="{cx}" cy="{cy + 6}" rx="9" ry="6.5" fill="#2B1B12"/>'
               f'<path d="M{cx} {cy + 12} v7 M{cx - 9} {cy + 21} q9 7 18 0" stroke="#2B1B12" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
               f'<path d="M{cx - 5} {cy + 24} q5 12 10 0z" fill="#F27C8F"/>'
               f'<ellipse class="deye" cx="{cx - 16}" cy="{cy - 14}" rx="5" ry="6" fill="#2B1B12"/>'
               f'<ellipse class="deye" cx="{cx + 16}" cy="{cy - 14}" rx="5" ry="6" fill="#2B1B12"/>'
               f'<circle cx="{cx - 14}" cy="{cy - 16}" r="1.6" fill="#fff"/><circle cx="{cx + 18}" cy="{cy - 16}" r="1.6" fill="#fff"/></g>')
        box = f'<rect class="dbx" x="{cx - 64}" y="{cy - 60}" width="128" height="114" rx="10" fill="none" stroke="{CYAN}" stroke-width="2.2"/>'
        bx, bw = x + 160, w - 160 - 16
        bars = ""
        for k, (lab, v, col) in enumerate(preds):
            by = y + 66 + k * 58
            bars += (t(bx, by, lab, "m", 12, TEXT if k == 0 else MUTED) + t(bx + bw, by, f"{v:.2f}", "mb", 12, col if k == 0 else DIM, "end")
                     + f'<rect x="{bx}" y="{by + 10}" width="{bw}" height="8" rx="4" fill="{LINE2}"/>'
                     + f'<rect class="pb{k}" x="{bx}" y="{by + 10}" width="{max(bw * v, 6):.1f}" height="8" rx="4" fill="{col}"/>')
        top = f'<g class="top">' + chip(cx - 64, y + 16, "good boy  ✓", GREEN) + "</g>"
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#141726"/>' + dog + box + bars + top

    return archive_tile("ad", "2024  ·  COMPUTER VISION", "Dog breed prediction",
                        "A CNN behind a Django app. Upload a photo of a dog and get its breed.",
                        visual, css, "", "Dog breed prediction, a CNN behind a Django app")


def bubble(x, y, lines, fill, ink, align="left", cls="", delay=0, size=14):
    w = max(measure(l, "b", size) for l in lines) + 28
    h = len(lines) * 20 + 20
    bx = x if align == "left" else x - w
    c = f' class="{cls}" style="animation-delay:{delay}s"' if cls else ""
    r = "14"
    return (f'<g{c}><rect x="{bx:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="{r}" fill="{fill}"/>'
            + "".join(t(bx + 14, y + 26 + i * 20, l, "b", size, ink) for i, l in enumerate(lines)) + "</g>"), h


def tile_fishery():
    C = 8
    css = (f".bq{{transform-box:fill-box;transform-origin:bottom right;animation:bq {C}s cubic-bezier(.3,1.4,.5,1) infinite both}}"
           "@keyframes bq{0%,4%{opacity:0;transform:scale(.6)}9%,88%{opacity:1;transform:scale(1)}95%,100%{opacity:0}}"
           f".ba{{transform-box:fill-box;transform-origin:bottom left;animation:ba {C}s cubic-bezier(.3,1.4,.5,1) infinite both}}"
           "@keyframes ba{0%,40%{opacity:0;transform:scale(.6)}45%,88%{opacity:1;transform:scale(1)}95%,100%{opacity:0}}"
           f".ty{{animation:ty {C}s ease infinite both}}@keyframes ty{{0%,16%{{opacity:0}}19%,38%{{opacity:1}}41%,100%{{opacity:0}}}}"
           ".dot{animation:dot 1s ease-in-out infinite}@keyframes dot{0%,100%{transform:translateY(0);opacity:.5}50%{transform:translateY(-4px);opacity:1}}"
           ".fish{animation:fish 14s linear infinite}@keyframes fish{from{transform:translateX(-80px)}to{transform:translateX(440px)}}"
           ".fish2{animation:fish 19s linear infinite;animation-delay:-8s}")
    for k, win in enumerate([[(0, 33)], [(33, 66)], [(66, 100)]]):
        css += blink_keyframes(f"lg{k}", win) + f".lg{k}{{animation:lg{k} 6s steps(1,end) infinite}}"

    def fish(x, y, s, col, cls):
        return (f'<g class="{cls}"><g transform="translate({x} {y}) scale({s})">'
                f'<path d="M0 0 C 14 -14, 40 -14, 52 0 C 40 14, 14 14, 0 0 Z" fill="{col}"/>'
                f'<path d="M-2 0 L -16 -10 L -16 10 Z" fill="{col}"/><circle cx="40" cy="-3" r="2.4" fill="{BG}"/></g></g>')

    def visual(x, y, w, h):
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0C1A26"/>',
               fish(x, y + 196, .7, "#1F4E66", "fish"), fish(x, y + 60, .5, "#1A3F55", "fish fish2")]
        q, qh = bubble(x + w - 16, y + 18, ["Water looks cloudy.", "Should I worry?"], VIOLET, "#fff", "right", "bq")
        out.append(q)
        ty_ = y + 18 + qh + 12
        dots = "".join(f'<circle class="dot" style="animation-delay:{k * .15:.2f}s" cx="{x + 34 + k * 12}" cy="{ty_ + 18}" r="3.5" fill="{MUTED}"/>' for k in range(3))
        out.append(f'<g class="ty"><rect x="{x + 16}" y="{ty_}" width="66" height="36" rx="14" fill="{LINE2}"/>{dots}</g>')
        a, _ = bubble(x + 16, ty_, ["Check ammonia and oxygen", "first. Here's how to test…"], "#1E2A3D", TEXT, "left", "ba")
        out.append(a)
        lx = x + 16
        for k, (code, word) in enumerate((("EN", "Hello"), ("HI", "Namaste"), ("TE", "Namaskaram"))):
            out.append(f'<g class="lg{k}" style="opacity:0">' + chip(lx, y + h - 38, f"{code} · {word}", CYAN) + "</g>")
        return "".join(out)

    return archive_tile("af", "2025  ·  LLM ASSISTANT", "Fishery News chatbot",
                        "An aquaculture assistant for fish farmers, in English, Hindi and Telugu.",
                        visual, css, "", "Fishery News chatbot, an aquaculture assistant in three languages")


def tile_replygenie():
    C = 8
    reply = ["Hi Sam, sorry for the wait!", "Your order left us today,", "tracking is on its way."]
    css = (f".mail{{animation:mail {C}s ease infinite both}}@keyframes mail{{0%{{opacity:0;transform:translateY(-10px)}}6%,88%{{opacity:1;transform:none}}95%,100%{{opacity:0}}}}"
           f".gen{{animation:gen {C}s ease infinite both}}@keyframes gen{{0%,14%{{opacity:0}}18%,88%{{opacity:1}}95%,100%{{opacity:0}}}}"
           f".snd{{transform-box:fill-box;transform-origin:center;animation:snd {C}s cubic-bezier(.3,1.5,.5,1) infinite both}}"
           "@keyframes snd{0%,64%{opacity:0;transform:scale(.5)}70%,88%{opacity:1;transform:scale(1)}95%,100%{opacity:0}}"
           ".spin{transform-box:fill-box;transform-origin:center;animation:spin 3s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}")

    def visual(x, y, w, h):
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#151321"/>']
        mx, mw = x + 16, w - 32
        out.append(f'<g class="mail"><rect x="{mx}" y="{y + 16}" width="{mw}" height="62" rx="12" fill="#1F1B30" stroke="{LINE2}"/>'
                   f'<circle cx="{mx + 22}" cy="{y + 47}" r="11" fill="{PINK}"/>' + t(mx + 22, y + 52, "S", "mb", 12, BG, "middle")
                   + t(mx + 42, y + 41, "Sam  ·  1 new message", "m", 12, DIM)
                   + t(mx + 42, y + 62, "Where's my order? It's been a week.", "b", 14, TEXT) + "</g>")
        ry = y + 92
        out.append(f'<g class="gen"><rect x="{mx}" y="{ry}" width="{mw}" height="{h - (ry - y) - 16}" rx="12" fill="#1A2034" stroke="{VIOLET}" stroke-opacity=".6"/>'
                   + star(mx + 22, ry + 22, 8, "url(#brand)", "spin")
                   + t(mx + 38, ry + 27, "ReplyGenie is drafting…", "m", 12, VIOLET) + "</g>")
        for k, line in enumerate(reply):
            lw = measure(line, "b", 14) + 4
            ly = ry + 54 + k * 22
            st, en = (.22 + k * .12), (.22 + k * .12 + .1)
            out.append(f'<clipPath id="rl{k}"><rect x="{mx + 16}" y="{ly - 16}" width="0" height="22">'
                       f'<animate attributeName="width" values="0;0;{lw:.0f};{lw:.0f};0" keyTimes="0;{st:.2f};{en:.2f};.94;1" dur="{C}s" repeatCount="indefinite"/></rect></clipPath>'
                       f'<g clip-path="url(#rl{k})">' + t(mx + 16, ly, line, "b", 14, TEXT) + "</g>")
        out.append(f'<g class="snd">' + chip(mx + mw - 82, y + h - 46, "send  ✓", GREEN) + "</g>")
        return "".join(out)

    return archive_tile("ar", "2024  ·  NLP  ·  DJANGO", "ReplyGenie",
                        "A Django app that reads customer queries and drafts the replies.",
                        visual, css, BRAND, "ReplyGenie, a Django app that drafts replies to customer queries")


# =================================================================== capabilities
def capabilities():
    PW, GAP, H = 384, 24, 590
    VX, VY, VW, VH = 28, 78, 328, 300
    css = [RISE]
    defs = [BRAND, grain_pattern("g2", 72, 4)]
    parts = []
    specs = [
        ("01", "GENERATE", "Diffusion & editing", "Conditioning, LoRA adapters, inpainting and multi-view generation."),
        ("02", "SEE", "Detection & segmentation", "Datasets, object detection and pixel-accurate masks and matting."),
        ("03", "REASON", "Agentic pipelines", "Planning, tool use and loops that check results before they ship."),
    ]
    visuals = [vis_generate, vis_see, vis_reason]
    for i, ((n, lab, title, desc), fn) in enumerate(zip(specs, visuals)):
        px = i * (PW + GAP)
        clip = f'<clipPath id="cv{i}"><rect x="{px + VX}" y="{VY}" width="{VW}" height="{VH}" rx="18"/></clipPath>'
        defs.append(clip)
        vcss, vdefs, vbody = fn(px + VX, VY, VW, VH, i)
        css.append(vcss)
        defs.append(vdefs)
        parts.append(
            f'<g class="rise" style="animation-delay:{i * .15:.2f}s">'
            f'<rect x="{px + .5}" y=".5" width="{PW - 1}" height="{H - 1}" rx="24" fill="{BG}" stroke="{LINE}"/>'
            + t(px + 28, 50, f"{n} — {lab}", "m", 14, DIM, ls=2.2)
            + f'<g clip-path="url(#cv{i})"><rect x="{px + VX}" y="{VY}" width="{VW}" height="{VH}" fill="{PANEL2}"/>{vbody}'
            f'<rect x="{px + VX}" y="{VY}" width="{VW}" height="{VH}" fill="url(#g2)"/></g>'
            f'<rect x="{px + VX + .5}" y="{VY + .5}" width="{VW - 1}" height="{VH - 1}" rx="18" fill="none" stroke="{LINE2}"/>'
            + t(px + 28, 438, title, "d", round(min(29, VW / (measure(title, "d", 1) - .014 * len(title))), 1), TEXT, ls=-.4)
            + "".join(t(px + 28, 474 + j * 28, l, "b", 18, MUTED) for j, l in enumerate(wrap(desc, "b", 18, VW)))
            + "</g>")
    return svg(W, H, "What I work on: diffusion and image editing, detection and segmentation, agentic pipelines",
               "".join(css), "".join(parts), "".join(defs), ("d", "b", "m", "mb"))


def vis_generate(x, y, w, h, i):
    C = 8
    hz = y + h * .62
    scene = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#sky)"/>'
        f'<circle cx="{x + w * .62}" cy="{hz - 6}" r="78" fill="url(#sunglow)"/>'
        f'<circle cx="{x + w * .62}" cy="{hz - 6}" r="40" fill="url(#sun)"/>'
        f'<path d="M{x} {hz} L{x + 40} {hz - 44} L{x + 92} {hz - 18} L{x + 150} {hz - 78} L{x + 214} {hz - 26} '
        f'L{x + 262} {hz - 58} L{x + w} {hz - 20} L{x + w} {hz} Z" fill="#3B2C7E"/>'
        f'<path d="M{x} {hz} L{x + 70} {hz - 24} L{x + 120} {hz - 8} L{x + 190} {hz - 40} L{x + 250} {hz - 6} '
        f'L{x + w} {hz - 30} L{x + w} {hz} Z" fill="#22195A"/>'
        f'<rect x="{x}" y="{hz}" width="{w}" height="{y + h - hz}" fill="url(#lake)"/>'
        + "".join(f'<rect x="{x + w * .62 - 30 + k * 7}" y="{hz + 10 + k * 13}" width="{60 - k * 14}" height="3" rx="1.5" '
                  f'fill="{AMBER}" opacity="{.7 - k * .14:.2f}"/>' for k in range(4))
    )
    defs = (
        f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#170F3D"/>'
        f'<stop offset=".35" stop-color="#4E35A3"/><stop offset=".55" stop-color="#D864A6"/><stop offset=".62" stop-color="#FFB070"/></linearGradient>'
        f'<radialGradient id="sun"><stop offset="0" stop-color="#FFF4C7"/><stop offset="1" stop-color="#FFB347"/></radialGradient>'
        f'<radialGradient id="sunglow"><stop offset="0" stop-color="#FFC56B" stop-opacity=".6"/><stop offset="1" stop-color="#FFC56B" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="lake" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2A1F66"/><stop offset="1" stop-color="#0D0A24"/></linearGradient>'
        f'<filter id="dz" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".05" numOctaves="2" seed="4"/>'
        f'<feDisplacementMap in="SourceGraphic" scale="0" xChannelSelector="R" yChannelSelector="G">'
        f'<animate attributeName="scale" values="70;70;0;0;70" keyTimes="0;.08;.5;.86;1" dur="{C}s" repeatCount="indefinite"/></feDisplacementMap></filter>'
    )
    css = (f".nz{{animation:nz {C}s linear infinite}}@keyframes nz{{0%,8%{{opacity:1}}50%,86%{{opacity:0}}100%{{opacity:1}}}}"
           + blink_keyframes("s0", [(0, 12), (88, 100)]) + blink_keyframes("s1", [(12, 22)]) + blink_keyframes("s2", [(22, 32)])
           + blink_keyframes("s3", [(32, 42)]) + blink_keyframes("s4", [(42, 50)]) + blink_keyframes("s5", [(50, 88)])
           + "".join(f".s{k}{{opacity:0;animation:s{k} {C}s steps(1,end) infinite}}" for k in range(6)))
    steps = ["t = 1000", "t = 750", "t = 500", "t = 250", "t = 50", "t = 0  ✓"]
    chips = ""
    for k, s in enumerate(steps):
        col = GREEN if k == 5 else TEXT
        chips += (f'<g class="s{k}"><rect x="{x + 14}" y="{y + 14}" width="{measure(s, "mb", 14) + 24:.0f}" height="30" rx="15" '
                  f'fill="{BG}" fill-opacity=".72" stroke="{LINE2}"/>' + t(x + 26, y + 34, s, "mb", 14, col) + "</g>")
    body = (f'<g filter="url(#dz)">{scene}</g>' + colour_noise(x, y, w, h, 5, 3, "nz", ' opacity="1"') + chips)
    return css, defs, body


def flower(cx, cy, r, petal, centre):
    out = []
    for k in range(6):
        a = k * 60 * math.pi / 180
        out.append(f'<ellipse cx="{cx + math.cos(a) * r * .58:.1f}" cy="{cy + math.sin(a) * r * .58:.1f}" rx="{r * .46:.1f}" '
                   f'ry="{r * .32:.1f}" transform="rotate({k * 60} {cx + math.cos(a) * r * .58:.1f} {cy + math.sin(a) * r * .58:.1f})" fill="{petal}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .3:.1f}" fill="{centre}"/>')
    return "".join(out)


def leaf(x, y, s, rot, fill="#3FBF7F", vein="#1F7A4D"):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            f'<path d="M0 0 C 18 -40, 70 -58, 110 -50 C 100 -10, 60 22, 0 0 Z" fill="{fill}"/>'
            f'<path d="M2 -1 C 40 -18, 70 -32, 106 -48" stroke="{vein}" stroke-width="2" fill="none"/>'
            "</g>")


def chip(x, y, label, color, cls="", delay=0, ink=BG):
    w = measure(label, "mb", 13) + 18
    c = f' class="{cls}" style="animation-delay:{delay}s"' if cls else ""
    return (f'<g{c}><rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="24" rx="6" fill="{color}"/>'
            + t(x + 9, y + 16.5, label, "mb", 13, ink) + "</g>")


def vis_see(x, y, w, h, i):
    C = 7
    css = (f".sc{{animation:sc {C}s linear infinite}}@keyframes sc{{0%{{transform:translateY(0);opacity:0}}4%{{opacity:1}}"
           f"30%{{transform:translateY({h - 8}px);opacity:1}}32%,100%{{transform:translateY({h - 8}px);opacity:0}}}}"
           f".bx{{stroke-dasharray:600;animation:bx {C}s ease infinite both}}"
           "@keyframes bx{0%,28%{stroke-dashoffset:600;opacity:1}40%{stroke-dashoffset:0}88%{stroke-dashoffset:0;opacity:1}95%,100%{opacity:0}}"
           f".ch{{animation:ch {C}s ease infinite both}}@keyframes ch{{0%,34%{{opacity:0;transform:translateY(5px)}}40%,88%{{opacity:1;transform:none}}95%,100%{{opacity:0}}}}"
           f".mk{{animation:mk {C}s ease infinite both}}@keyframes mk{{0%,40%{{opacity:0}}50%,86%{{opacity:.5}}95%,100%{{opacity:0}}}}")
    defs = (f'<linearGradient id="gh" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12313A"/>'
            f'<stop offset="1" stop-color="#0B1A1F"/></linearGradient>')
    fx, fy = x + 92, y + 108
    bx, by = x + 236, y + 214
    scene = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#gh)"/>'
        f'<path d="M{fx} {fy + 20} C {fx + 6} {fy + 90}, {fx - 10} {fy + 150}, {fx} {y + h}" stroke="#2F8F5B" stroke-width="5" fill="none"/>'
        + leaf(fx, fy + 120, .75, -20) + leaf(fx, fy + 150, .62, 200)
        + flower(fx, fy, 40, "#FF9BD2", AMBER)
        + leaf(x + 186, y + 128, 1.05, -38, "#4CC38A", "#237A50")
        + f'<path d="M{bx - 24} {by - 6} C {bx - 24} {by + 26}, {bx} {by + 40}, {bx} {by + 40} C {bx} {by + 40}, {bx + 24} {by + 26}, {bx + 24} {by - 6} '
          f'C {bx + 24} {by - 22}, {bx - 24} {by - 22}, {bx - 24} {by - 6} Z" fill="#F0435A"/>'
        + "".join(f'<circle cx="{bx + dx}" cy="{by + dy}" r="1.6" fill="#FFE08A"/>'
                  for dx, dy in ((-10, -2), (6, -6), (-4, 10), (10, 8), (0, 22), (-14, 12)))
        + f'<path d="M{bx - 14} {by - 16} L {bx} {by - 30} L {bx + 14} {by - 16} Z" fill="#2F8F5B"/>'
    )
    mask = f'<g class="mk">{flower(fx, fy, 40, CYAN, CYAN)}</g>'
    boxes = (
        f'<rect class="bx" x="{fx - 50}" y="{fy - 50}" width="100" height="100" rx="8" fill="none" stroke="{CYAN}" stroke-width="2.4"/>'
        f'<rect class="bx" style="animation-delay:.35s" x="{x + 176}" y="{y + 52}" width="126" height="86" rx="8" fill="none" stroke="{GREEN}" stroke-width="2.4"/>'
        f'<rect class="bx" style="animation-delay:.7s" x="{bx - 34}" y="{by - 40}" width="68" height="88" rx="8" fill="none" stroke="{AMBER}" stroke-width="2.4"/>'
        + chip(fx - 50, fy - 80, "flower 0.97", CYAN, "ch")
        + chip(x + 176, y + 22, "leaf 0.94", GREEN, "ch", .35)
        + chip(bx - 34 - 40, by - 70, "berry 0.91", AMBER, "ch", .7)
    )
    scan = f'<rect class="sc" x="{x}" y="{y + 4}" width="{w}" height="2" fill="{CYAN}"/><rect class="sc" x="{x}" y="{y - 36}" width="{w}" height="40" fill="url(#scg)"/>'
    defs += (f'<linearGradient id="scg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{CYAN}" stop-opacity=".25"/></linearGradient>')
    return css, defs, scene + mask + scan + boxes


def vis_reason(x, y, w, h, i):
    C = 7
    cx = x + w / 2 - 10
    nw, nh = 170, 42
    names = ["brief", "plan", "tools", "judge", "result"]
    ys = [y + 22 + k * 56 for k in range(5)]
    css = []
    windows = {"brief": [(0, 7)], "plan": [(9, 17)], "tools": [(19, 27), (55, 63)], "judge": [(29, 37), (65, 73)], "result": [(78, 98)]}
    body = []
    for k in range(4):
        body.append(f'<rect x="{cx - 1}" y="{ys[k] + nh}" width="2" height="{56 - nh}" fill="{LINE2}"/>')
    jy, ty_ = ys[3] + nh / 2, ys[2] + nh / 2
    r_path = f'M{cx + nw / 2} {jy} C {cx + nw / 2 + 70} {jy}, {cx + nw / 2 + 70} {ty_}, {cx + nw / 2} {ty_}'
    body.append(f'<path d="{r_path}" stroke="{AMBER}" stroke-width="2" stroke-dasharray="5 6" fill="none" opacity=".8"/>')
    lx = cx + nw / 2 + 64
    body.append(f'<text class="m" font-size="13" fill="{AMBER}" text-anchor="middle" x="{lx}" y="{(jy + ty_) / 2}" '
                f'transform="rotate(90 {lx} {(jy + ty_) / 2})" letter-spacing="1.5">retry</text>')
    for k, n in enumerate(names):
        hl = GREEN if n == "result" else VIOLET
        css.append(blink_keyframes(f"h{n}", windows[n]) + f".h{n}{{opacity:0;animation:h{n} {C}s steps(1,end) infinite}}")
        body.append(f'<rect x="{cx - nw / 2}" y="{ys[k]}" width="{nw}" height="{nh}" rx="12" fill="{BG}" stroke="{LINE2}" stroke-width="1.5"/>')
        body.append(f'<rect class="h{n}" x="{cx - nw / 2}" y="{ys[k]}" width="{nw}" height="{nh}" rx="12" fill="{hl}" fill-opacity=".14" stroke="{hl}" stroke-width="1.8"/>')
        body.append(f'<circle cx="{cx - nw / 2 + 20}" cy="{ys[k] + nh / 2}" r="4" fill="{GREEN if n == "result" else DIM}"/>')
        body.append(t(cx - nw / 2 + 36, ys[k] + nh / 2 + 6, n, "m", 16, TEXT))
    css.append(blink_keyframes("jx", [(31, 44)]) + f".jx{{opacity:0;animation:jx {C}s steps(1,end) infinite}}")
    css.append(blink_keyframes("jo", [(67, 98)]) + f".jo{{opacity:0;animation:jo {C}s steps(1,end) infinite}}")
    body.append(f'<g class="jx">' + chip(cx - nw / 2 - 8 - measure("✗ off", "mb", 13) - 18, ys[3] + 9, "✗ off", RED, ink=BG) + "</g>")
    body.append(f'<g class="jo">' + chip(cx - nw / 2 - 8 - measure("✓ pass", "mb", 13) - 18, ys[3] + 9, "✓ pass", GREEN) + "</g>")
    c = [(cx, ys[k] + nh / 2) for k in range(5)]
    route = (f"M{c[0][0]} {c[0][1]} L{c[1][0]} {c[1][1]} L{c[2][0]} {c[2][1]} L{c[3][0]} {c[3][1]} "
             f"L{cx + nw / 2} {jy} C {cx + nw / 2 + 70} {jy}, {cx + nw / 2 + 70} {ty_}, {cx + nw / 2} {ty_} "
             f"L{c[2][0]} {c[2][1]} L{c[3][0]} {c[3][1]} L{c[4][0]} {c[4][1]}")
    body.append(f'<circle r="7" fill="{CYAN}"><animateMotion dur="{C}s" repeatCount="indefinite" path="{route}" '
                'keyPoints="0;1;1" keyTimes="0;.78;1" calcMode="linear"/>'
                '<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.78;.8;1" dur="7s" repeatCount="indefinite"/></circle>')
    return "".join(css), "", "".join(body)


# =================================================================== project cards
def mallow_logo(x, y, s, blink=True):
    k = s / 64
    eyes = (f'<g class="{"mlook" if blink else ""}"><rect class="{"meye" if blink else ""}" x="19.5" y="20" width="8" height="15" rx="4" fill="#f4f4f2"/>'
            f'<rect class="{"meye" if blink else ""}" x="36.5" y="20" width="8" height="15" rx="4" fill="#f4f4f2"/></g>')
    return f'<g transform="translate({x} {y}) scale({k:.3f})"><circle cx="32" cy="32" r="30" fill="#161614"/>{eyes}</g>'


def card_mallow():
    rnd = random.Random(5)
    C = 10
    lx, colw = PAD, 470
    wx, wy, ww = 600, 36, 1200 - 600 - 36
    css = [RISE,
           ".meye{transform-box:fill-box;transform-origin:center;animation:mblink 4.5s infinite}"
           "@keyframes mblink{0%,46%,52%,100%{transform:scaleY(1)}49%{transform:scaleY(.12)}}"
           ".mlook{animation:mlook 7s ease-in-out infinite}@keyframes mlook{0%,35%{transform:translateX(0)}42%,62%{transform:translateX(3px)}70%,100%{transform:translateX(0)}}",
           f".tile{{transform-box:fill-box;transform-origin:center;animation:tile {C}s cubic-bezier(.3,1.4,.5,1) infinite both}}"
           "@keyframes tile{0%{opacity:0;transform:scale(.6)}4%{opacity:1;transform:scale(1)}80%{opacity:1;transform:scale(1)}86%,100%{opacity:0;transform:scale(.92)}}",
           f".bb{{stroke-dasharray:300;animation:bb {C}s ease infinite both}}"
           "@keyframes bb{0%,8%{stroke-dashoffset:300}16%,80%{stroke-dashoffset:0;opacity:1}86%,100%{opacity:0}}",
           f".rej{{animation:rej {C}s ease infinite both}}@keyframes rej{{0%,30%{{opacity:1}}36%,80%{{opacity:.2}}86%,100%{{opacity:0}}}}",
           f".ok{{transform-box:fill-box;transform-origin:center;animation:ok {C}s ease infinite both}}"
           "@keyframes ok{0%,22%{opacity:0;transform:scale(.3)}27%,80%{opacity:1;transform:scale(1)}86%,100%{opacity:0}}",
           f".exp{{animation:exp {C}s ease infinite both}}@keyframes exp{{0%,58%{{opacity:.35}}64%,84%{{opacity:1}}90%,100%{{opacity:.35}}}}",
           ".caret{animation:caret 1s steps(1,end) infinite}@keyframes caret{50%{opacity:0}}"]
    for k, win in enumerate([[(0, 14)], [(14, 34)], [(34, 58)], [(58, 100)]]):
        css.append(blink_keyframes(f"st{k}", win) + f".st{k}{{opacity:0;animation:st{k} {C}s steps(1,end) infinite}}")

    # left column
    left = (f'<g class="rise"><rect x="{lx}" y="52" width="76" height="76" rx="22" fill="{CREAM}"/>{mallow_logo(lx + 6, 58, 64)}</g>'
            + f'<g class="rise" style="animation-delay:.1s">' + t(lx + 98, 82, "FEATURED PROJECT", "m", 14, DIM, ls=2.4)
            + t(lx + 98, 112, "mallow.host", "mb", 18, CREAM) + "</g>")
    left += f'<g class="rise" style="animation-delay:.18s">' + t(lx - 4, 228, "Mallow", "d", 92, CREAM, ls=-3) + "</g>"
    sub = "the AI agent for vision datasets"
    ss = min(42, colw / measure(sub, "s", 1))
    left += f'<g class="rise" style="animation-delay:.26s">' + t(lx, 284, sub, "s", round(ss), "url(#brand)") + "</g>"
    body_txt = ("Describe what your model should learn to see. Mallow finds real images, sorts them, "
                "has AI review the labels and exports a dataset ready to train.")
    lines = wrap(body_txt, "b", 20, colw)
    left += (f'<g class="rise" style="animation-delay:.34s">'
             + "".join(t(lx, 336 + j * 31, l, "b", 20, MUTED) for j, l in enumerate(lines)) + "</g>")
    cy = 336 + (len(lines) - 1) * 31 + 44
    cta = "Open mallow.host  ↗"
    cw = measure(cta, "dm", 19) + 44
    left += (f'<g class="rise" style="animation-delay:.42s"><rect x="{lx}" y="{cy}" width="{cw:.0f}" height="50" rx="25" fill="{CREAM}"/>'
             + t(lx + 22, cy + 32, cta, "dm", 19, INK) + "</g>")

    # right: app window
    win = []
    wh = 0
    inner_x = wx + 20
    win.append(t(wx + 86, wy + 27, "mallow  ·  new dataset", "m", 13, DIM))
    for k, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
        win.append(f'<circle cx="{wx + 22 + k * 18}" cy="{wy + 22}" r="5.5" fill="{col}" opacity=".85"/>')
    win.append(f'<rect x="{wx}" y="{wy + 44}" width="{ww}" height="1" fill="{LINE2}"/>')
    py = wy + 62
    prompt = "ripe vs unripe strawberries"
    pw_ = measure(prompt, "m", 17)
    win.append(f'<rect x="{inner_x}" y="{py}" width="{ww - 40}" height="50" rx="14" fill="{PANEL2}" stroke="{LINE2}"/>')
    win.append(t(inner_x + 18, py + 32, "›", "mb", 19, VIOLET))
    win.append(f'<clipPath id="type"><rect x="{inner_x + 40}" y="{py + 8}" width="0" height="34">'
               f'<animate attributeName="width" values="0;{pw_ + 4:.0f};{pw_ + 4:.0f};0" keyTimes="0;.12;.9;1" dur="{C}s" repeatCount="indefinite"/></rect></clipPath>')
    win.append(f'<g clip-path="url(#type)">' + t(inner_x + 40, py + 32, prompt, "m", 17, TEXT) + "</g>")
    win.append(f'<rect class="caret" x="{inner_x + 40}" y="{py + 15}" width="2" height="21" fill="{TEXT}">'
               f'<animate attributeName="x" values="{inner_x + 40};{inner_x + 42 + pw_:.0f};{inner_x + 42 + pw_:.0f};{inner_x + 40}" '
               f'keyTimes="0;.12;.9;1" dur="{C}s" repeatCount="indefinite"/></rect>')
    # status line
    sy = py + 82
    for k, (s, col) in enumerate((("planning classes…", MUTED), ("searching 24 image sources…", MUTED),
                                  ("AI reviewing labels…", AMBER), ("ready to train  ✓", GREEN))):
        win.append(f'<g class="st{k}">' + t(inner_x, sy, s, "m", 15, col) + "</g>")
    # tiles
    cols, tw, th, gap = 5, 92, 84, 12
    gx = inner_x + (ww - 40 - (cols * tw + (cols - 1) * gap)) / 2
    ty0 = sy + 20
    rejected = {3, 7}
    for n in range(10):
        r_, c_ = divmod(n, cols)
        tx, ty = gx + c_ * (tw + gap), ty0 + r_ * (th + gap)
        ripe = rnd.random() < .6
        berry, seed = ("#F0435A", "#FFE08A") if ripe else ("#9BD35A", "#F4FFD6")
        bg = rnd.choice(("#1A1D2C", "#1E1A2A", "#182226", "#211C1C"))
        d = 1.5 + n * .1
        bx, by = tx + tw / 2 + rnd.uniform(-10, 10), ty + th / 2 + 6 + rnd.uniform(-5, 4)
        cls = "tile rej" if n in rejected else "tile"
        win.append(
            f'<g class="{cls}" style="animation-delay:{d:.2f}s"><rect x="{tx:.1f}" y="{ty:.1f}" width="{tw}" height="{th}" rx="12" fill="{bg}" stroke="{LINE2}"/>'
            f'<path d="M{bx - 15:.1f} {by - 4:.1f} C {bx - 15:.1f} {by + 16:.1f}, {bx:.1f} {by + 26:.1f}, {bx:.1f} {by + 26:.1f} C {bx:.1f} {by + 26:.1f}, '
            f'{bx + 15:.1f} {by + 16:.1f}, {bx + 15:.1f} {by - 4:.1f} C {bx + 15:.1f} {by - 14:.1f}, {bx - 15:.1f} {by - 14:.1f}, {bx - 15:.1f} {by - 4:.1f} Z" fill="{berry}"/>'
            + "".join(f'<circle cx="{bx + dx:.1f}" cy="{by + dy:.1f}" r="1.3" fill="{seed}"/>' for dx, dy in ((-6, -2), (5, -4), (-2, 7), (7, 6), (0, 16)))
            + f'<path d="M{bx - 9:.1f} {by - 11:.1f} L {bx:.1f} {by - 21:.1f} L {bx + 9:.1f} {by - 11:.1f} Z" fill="#2F8F5B"/></g>')
        if n in rejected:
            win.append(f'<g class="ok" style="animation-delay:{d:.2f}s"><circle cx="{tx + tw - 14:.1f}" cy="{ty + 14:.1f}" r="9" fill="{RED}"/>'
                       f'<path d="M{tx + tw - 18:.1f} {ty + 10:.1f} l8 8 M{tx + tw - 10:.1f} {ty + 10:.1f} l-8 8" stroke="{BG}" stroke-width="2.2"/></g>')
        else:
            col = CYAN if ripe else GREEN
            win.append(f'<rect class="bb" style="animation-delay:{d:.2f}s" x="{bx - 22:.1f}" y="{by - 26:.1f}" width="44" height="56" rx="6" fill="none" stroke="{col}" stroke-width="2"/>'
                       f'<g class="ok" style="animation-delay:{d:.2f}s"><circle cx="{tx + tw - 14:.1f}" cy="{ty + 14:.1f}" r="9" fill="{GREEN}"/>'
                       f'<path d="M{tx + tw - 19:.1f} {ty + 14:.1f} l3.5 3.5 l6 -7" stroke="{BG}" stroke-width="2.2" fill="none"/></g>')
    ey = ty0 + 2 * th + gap + 22
    ex = inner_x
    stat = "1,240 images  ·  2 classes"
    win.append(f'<g class="exp">' + t(ex, ey + 24, stat, "m", 15, MUTED))
    x2 = inner_x + ww - 40
    for lab in ("COCO", "YOLO"):
        cw2 = measure(lab, "mb", 14, 1.5) + 28
        x2 -= cw2
        win.append(f'<rect x="{x2:.1f}" y="{ey + 2}" width="{cw2:.1f}" height="32" rx="16" fill="{VIOLET}" fill-opacity=".16" stroke="{VIOLET}"/>'
                   + t(x2 + 14, ey + 23, lab, "mb", 14, TEXT, ls=1.5))
        x2 -= 10
    win.append(t(x2 - 4, ey + 24, "export →", "m", 15, VIOLET, "end") + "</g>")
    wh = ey + 34 + 22 - wy
    H = int(max(wy + wh + 36, cy + 50 + 52))
    window = (f'<g class="rise" style="animation-delay:.3s"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="20" fill="{PANEL}" stroke="{LINE2}"/>'
              + "".join(win) + "</g>")
    clip, frame = card(W, H, "mc", fill=INK)
    ad, ab, ac = aurora(W, H, [(860, 80, 380, VIOLET, .22, -40, 30, 20), (180, H, 300, CREAM, .06, 40, -20, 18)], "ma")
    css.append(ac)
    body = frame + f'<g clip-path="url(#mc)">{ab}{left}{window}<rect width="{W}" height="{H}" fill="url(#grain)"/></g>'
    return svg(W, H, "Mallow, the AI agent for vision datasets, at mallow.host", "".join(css), body,
               clip + ad + BRAND + grain_pattern(), ("d", "dm", "s", "b", "m", "mb"))


SMALL_W, SMALL_H = 590, 604


def small_card(cid, label, label_col, title, body_txt, cta, visual, css, defs, aria):
    clip, frame = card(SMALL_W, SMALL_H, cid)
    vx, vy, vw, vh = 24, 24, SMALL_W - 48, 286
    lines = wrap(body_txt, "b", 19, SMALL_W - 2 * 40)
    content = (
        f'<clipPath id="{cid}v"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="20"/></clipPath>'
        f'<g clip-path="url(#{cid}v)"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="{PANEL2}"/>{visual(vx, vy, vw, vh)}'
        f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#grain)"/></g>'
        f'<rect x="{vx + .5}" y="{vy + .5}" width="{vw - 1}" height="{vh - 1}" rx="20" fill="none" stroke="{LINE2}"/>'
        f'<g class="rise" style="animation-delay:.1s"><circle cx="46" cy="351" r="5" fill="{label_col}"/>'
        + t(60, 356, label, "m", 13, DIM, ls=2.2) + "</g>"
        + f'<g class="rise" style="animation-delay:.18s">' + t(38, 410, title, "d", 44, TEXT, ls=-1.2) + "</g>"
        + f'<g class="rise" style="animation-delay:.26s">' + "".join(t(40, 450 + j * 29, l, "b", 19, MUTED) for j, l in enumerate(lines)) + "</g>"
    )
    if cta:
        content += f'<g class="rise" style="animation-delay:.34s">' + t(40, SMALL_H - 40, cta, "dm", 19, CYAN) + "</g>"
    body = frame + f'<g clip-path="url(#{cid})">{content}</g>'
    return svg(SMALL_W, SMALL_H, aria, RISE + css, body, clip + defs + grain_pattern(), ("d", "dm", "b", "m"))


def card_mascotty():
    css = (".bob{animation:bob 3.4s ease-in-out infinite}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}"
           ".shd{transform-box:fill-box;transform-origin:center;animation:shd 3.4s ease-in-out infinite}"
           "@keyframes shd{0%,100%{transform:scaleX(1);opacity:.55}50%{transform:scaleX(.75);opacity:.25}}"
           ".spk{transform-box:fill-box;transform-origin:center;animation:spk 2.6s ease-in-out infinite}"
           "@keyframes spk{0%,100%{opacity:0;transform:scale(.3) rotate(0)}50%{opacity:1;transform:scale(1) rotate(45deg)}}"
           ".bub{transform-box:fill-box;transform-origin:bottom left;animation:bub 6s cubic-bezier(.3,1.5,.5,1) infinite}"
           "@keyframes bub{0%,10%{opacity:0;transform:scale(.4)}16%,70%{opacity:1;transform:scale(1)}76%,100%{opacity:0;transform:scale(.6)}}")
    defs = (f'<radialGradient id="spot" cx="50%" cy="42%" r="70%"><stop offset="0" stop-color="#FFFFFF"/>'
            f'<stop offset=".55" stop-color="#E4F4F1"/><stop offset="1" stop-color="#B9DED8"/></radialGradient>')

    def visual(x, y, w, h):
        cx, cy, s = x + w / 2, y + h / 2 - 8, 176
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#spot)"/>'
                f'<ellipse class="shd" cx="{cx}" cy="{cy + s / 2 + 10}" rx="62" ry="10" fill="#06525C" fill-opacity=".45"/>'
                f'<g class="bob">' + png_logo("mascotty.png", cx - s / 2, cy - s / 2, s) + "</g>"
                + f'<g class="bub"><rect x="{cx + 70}" y="{cy - 112}" width="98" height="44" rx="16" fill="{INK}"/>'
                  f'<path d="M{cx + 82} {cy - 70} l-10 16 l22 -16z" fill="{INK}"/>'
                + t(cx + 119, cy - 83, "hi there", "dm", 18, CREAM, "middle") + "</g>"
                + star(cx - 128, cy - 70, 13, "#F59E0B", "spk") + star(cx + 140, cy + 40, 10, "#0E9AA7", "spk", ' style="animation-delay:.9s"')
                + star(cx - 104, cy + 64, 8, "#E0529C", "spk", ' style="animation-delay:1.7s"'))
    return small_card("sm", "OPEN SOURCE  ·  MIT", VIOLET, "Mascotty",
                      "Expressive 3D mascots that give websites and AI assistants a face. A React and three.js studio, "
                      "HTML embeds and developer docs.",
                      "Open the live studio  ↗", visual, css, defs, "Mascotty, open-source 3D mascots for websites and AI assistants")


def card_farm():
    C = 7
    css = (f".lsc{{animation:lsc {C}s linear infinite}}@keyframes lsc{{0%{{transform:translateX(0);opacity:0}}4%{{opacity:1}}"
           f"34%{{transform:translateX(500px);opacity:1}}36%,100%{{transform:translateX(500px);opacity:0}}}}"
           f".heat{{animation:heat {C}s ease infinite both}}@keyframes heat{{0%,30%{{opacity:0}}42%,86%{{opacity:1}}94%,100%{{opacity:0}}}}"
           f".fbx{{stroke-dasharray:500;animation:fbx {C}s ease infinite both}}"
           "@keyframes fbx{0%,38%{stroke-dashoffset:500;opacity:1}50%{stroke-dashoffset:0}86%{stroke-dashoffset:0;opacity:1}94%,100%{opacity:0}}"
           f".fch{{animation:fch {C}s ease infinite both}}@keyframes fch{{0%,48%{{opacity:0;transform:translateY(6px)}}54%,86%{{opacity:1;transform:none}}94%,100%{{opacity:0}}}}"
           f".fsg{{animation:fsg {C}s ease infinite both}}@keyframes fsg{{0%,60%{{opacity:0;transform:translateX(-8px)}}66%,86%{{opacity:1;transform:none}}94%,100%{{opacity:0}}}}")
    defs = (f'<linearGradient id="lf" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#2F9E62"/><stop offset="1" stop-color="#6BD68F"/></linearGradient>'
            f'<radialGradient id="ht"><stop offset="0" stop-color="#FF4D4D" stop-opacity=".75"/><stop offset=".6" stop-color="{AMBER}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="lsg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{GREEN}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{GREEN}" stop-opacity=".3"/></linearGradient>')

    def visual(x, y, w, h):
        ox, oy = x + 120, y + 236
        leaf_ = (f'<g transform="translate({ox} {oy}) rotate(-28)">'
                 f'<path d="M0 0 C 40 -120, 230 -150, 330 -40 C 230 40, 60 50, 0 0 Z" fill="url(#lf)"/>'
                 f'<path d="M4 -2 C 110 -40, 220 -50, 326 -40" stroke="#1E6B43" stroke-width="3" fill="none"/>'
                 + "".join(f'<path d="M{70 + k * 50} {-22 - k * 4} q 20 -30 50 -44" stroke="#1E6B43" stroke-width="2" fill="none" opacity=".8"/>'
                           f'<path d="M{70 + k * 50} {-22 - k * 4} q 24 18 52 22" stroke="#1E6B43" stroke-width="2" fill="none" opacity=".8"/>' for k in range(4))
                 + "".join(f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#6B4A1F" stroke="#D9B44A" stroke-width="2.5"/>'
                           f'<circle cx="{sx}" cy="{sy}" r="{sr * .45:.1f}" fill="#3B2A12"/>'
                           for sx, sy, sr in ((170, -58, 11), (196, -34, 8), (150, -30, 7), (210, -70, 6)))
                 + '<ellipse class="heat" cx="182" cy="-48" rx="64" ry="44" fill="url(#ht)"/>'
                 + f'<rect class="fbx" x="126" y="-92" width="104" height="80" rx="8" fill="none" stroke="{AMBER}" stroke-width="2.6"/>'
                 + "</g>")
        # where the box sits after rotation, roughly
        bx, by = ox + 136, oy - 190
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0E1A17"/>'
                + leaf_
                + f'<rect class="lsc" x="{x - 40}" y="{y}" width="40" height="{h}" fill="url(#lsg)"/>'
                + f'<rect class="lsc" x="{x}" y="{y}" width="2" height="{h}" fill="{GREEN}"/>'
                + f'<g class="fch">' + chip(bx, by, "early blight  0.93", AMBER) + "</g>"
                + f'<g class="fsg"><rect x="{x + 18}" y="{y + h - 54}" width="{measure("→ suggest a treatment", "m", 14) + 28:.0f}" height="36" rx="18" '
                  f'fill="{BG}" fill-opacity=".8" stroke="{GREEN}"/>' + t(x + 32, y + h - 31, "→ suggest a treatment", "m", 14, GREEN) + "</g>")
    return small_card("sf", "COMPUTER VISION  ·  AGRICULTURE", GREEN, "Farm Assistant",
                      "Spots plant diseases from a photo of a leaf, then suggests a treatment and what to plant for the "
                      "season and weather.",
                      "View the repo  ↗", visual, css, defs, "Farm Assistant, plant disease detection from leaf photos")


def card_greenpoll():
    H, C = 420, 9
    clip, frame = card(W, H, "gc")
    lx, colw = PAD, 470
    css = [RISE]
    left = (f'<g class="rise"><circle cx="{lx + 6}" cy="66" r="5" fill="{AMBER}"/>'
            + t(lx + 22, 71, "PRIVATE RESEARCH  ·  IN PROGRESS", "m", 13, DIM, ls=2.2) + "</g>"
            + f'<g class="rise" style="animation-delay:.1s">' + t(lx - 3, 146, "GreenPoll", "d", 64, TEXT, ls=-2) + "</g>")
    sub = "flower detection for pollination robots"
    ss = min(36, colw / measure(sub, "s", 1))
    left += f'<g class="rise" style="animation-delay:.18s">' + t(lx, 194, sub, "s", round(ss), "url(#brand)") + "</g>"
    lines = wrap("Transfer learning across apple, strawberry, tomato and kiwi, so a detector can adapt to a "
                 "new crop from only a few labelled images.", "b", 19, colw)
    left += (f'<g class="rise" style="animation-delay:.26s">'
             + "".join(t(lx, 240 + j * 29, l, "b", 19, MUTED) for j, l in enumerate(lines)) + "</g>")
    sy = 240 + len(lines) * 29 + 46
    x = lx
    for i, (v, lab) in enumerate((("16.6k", "IMAGES"), ("4", "CROPS"), ("few-shot", "TRANSFER"))):
        left += (f'<g class="rise" style="animation-delay:{.34 + i * .08:.2f}s">' + t(x, sy, v, "d", 34, TEXT, ls=-.8)
                 + t(x, sy + 28, lab, "m", 13, DIM, ls=2) + "</g>")
        x += max(measure(v, "d", 34), measure(lab, "m", 13, 2)) + 44

    vx, vy, vw, vh = 580, 28, W - 580 - 28, H - 56
    gy = vy + vh - 56
    rnd = random.Random(9)
    fl = [(vx + 70, gy - 150, 22, "#FF9BD2"), (vx + 160, gy - 96, 18, "#FDE68A"), (vx + 250, gy - 176, 24, "#C4B5FD"),
          (vx + 345, gy - 118, 20, "#FF9BD2"), (vx + 440, gy - 160, 22, "#FDE68A"), (vx + 520, gy - 90, 17, "#C4B5FD")]
    css.append(".sw{transform-box:fill-box;transform-origin:bottom;animation:sw 4.5s ease-in-out infinite}"
               "@keyframes sw{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}"
               f".rt{{stroke-dasharray:6 8}}"
               f".gb{{stroke-dasharray:240;animation:gb {C}s ease infinite both}}"
               "@keyframes gb{0%{stroke-dashoffset:240;opacity:1}5%{stroke-dashoffset:0}84%{stroke-dashoffset:0;opacity:1}92%,100%{opacity:0}}"
               f".gc{{animation:gc {C}s ease infinite both}}@keyframes gc{{0%{{opacity:0}}5%,84%{{opacity:1}}92%,100%{{opacity:0}}}}")
    v = [f'<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="#0E1A1C"/>',
         f'<rect x="{vx}" y="{gy}" width="{vw}" height="{vy + vh - gy}" fill="#132320"/>',
         f'<rect x="{vx}" y="{gy}" width="{vw}" height="1.5" fill="#24443B"/>']
    for k in range(7):
        v.append(f'<rect x="{vx + 20 + k * 82}" y="{vy}" width="1" height="{gy - vy}" fill="#16302B"/>')
    for (fx, fy, r, col) in fl:
        v.append(f'<g class="sw" style="animation-delay:{rnd.uniform(0, 2):.2f}s"><path d="M{fx} {fy + r * .5} C {fx + 6} {fy + 60}, {fx - 6} {gy - 30}, {fx} {gy}" '
                 f'stroke="#2F8F5B" stroke-width="3.5" fill="none"/>' + leaf(fx, (fy + gy) / 2 + 20, .45, -30) + flower(fx, fy, r, col, AMBER) + "</g>")
    pts = [(fx, fy) for fx, fy, _, _ in fl]
    route = f"M{vx + 20} {vy + 40} " + " ".join(f"L{px} {py - 46}" for px, py in pts) + f" L{vx + vw - 20} {vy + 40}"
    v.append(f'<path class="rt" d="{route}" stroke="{CYAN}" stroke-opacity=".55" stroke-width="2" fill="none"/>')
    n = len(fl)
    for k, (fx, fy, r, col) in enumerate(fl):
        d = .6 + k * (C * .78 - .6) / n
        s = r * 1.5
        conf = f"0.{rnd.randint(86, 98)}"
        v.append(f'<rect class="gb" style="animation-delay:{d:.2f}s" x="{fx - s:.1f}" y="{fy - s:.1f}" width="{2 * s:.1f}" height="{2 * s:.1f}" rx="6" '
                 f'fill="none" stroke="{CYAN}" stroke-width="2.2"/>')
        v.append(f'<g class="gc" style="animation-delay:{d:.2f}s">' + chip(fx - s, fy - s - 28, conf, CYAN) + "</g>")
    v.append(f'<g><circle r="9" fill="{BG}" stroke="{CYAN}" stroke-width="2.5"/><circle r="3" fill="{CYAN}"/>'
             f'<animateMotion dur="{C}s" repeatCount="indefinite" path="{route}" keyPoints="0;1;1" keyTimes="0;.82;1" calcMode="linear"/></g>')
    v.append(t(vx + 20, vy + vh - 20, "route planning  ·  detect  ·  visit", "m", 13, DIM, ls=1))
    visual = (f'<clipPath id="gv"><rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" rx="20"/></clipPath>'
              f'<g class="rise" style="animation-delay:.2s"><g clip-path="url(#gv)">{"".join(v)}<rect x="{vx}" y="{vy}" width="{vw}" height="{vh}" fill="url(#grain)"/></g>'
              f'<rect x="{vx + .5}" y="{vy + .5}" width="{vw - 1}" height="{vh - 1}" rx="20" fill="none" stroke="{LINE2}"/></g>')
    body = frame + f'<g clip-path="url(#gc)">{left}{visual}</g>'
    return svg(W, H, "GreenPoll, private research on flower detection for greenhouse pollination robots", "".join(css), body,
               clip + BRAND + grain_pattern(), ("d", "s", "b", "m", "mb"))


# =================================================================== toolkit
TOOLS = [
    [("Python", "python", None), ("PyTorch", "pytorch", None), ("Diffusers", "huggingface", "#FFD21E"),
     ("Transformers", "huggingface", "#FFD21E"), ("OpenCV", "opencv", None), ("ONNX", "onnx", "#FFFFFF"),
     ("FastAPI", "fastapi", None), ("Docker", "docker", None)],
    [("LangGraph", "langchain", "#FFFFFF"), ("Django", "django", "#44B78B"), ("Next.js", "nextdotjs", "#FFFFFF"),
     ("React", "react", None), ("three.js", "threedotjs", "#FFFFFF"), ("PostgreSQL", "postgresql", None),
     ("AWS", "aws", None), ("Azure", "azure", None)],
]


def toolkit():
    H = 236
    clip, frame = card(W, H, "tc")
    css, rows, logo_defs = [], [], {}
    for row in TOOLS:
        for name, logo, col in row:
            rep = {'fill="#252f3e"': 'fill="#FFFFFF"'} if logo == "aws" else None
            logo_defs.setdefault(logo, svg_logo(logo, 0, 0, 32, col, rep, lid=f"lg-{logo}"))
    for k, (items, y, dur) in enumerate(zip(TOOLS, (38, 134), (60, 68))):
        seq, x = [], 0
        while x < W + 400:
            for name, logo, col in items:
                tw = measure(name, "dm", 21)
                w = 64 + tw + 26
                seq.append(f'<g transform="translate({x:.1f} {y})"><rect width="{w:.1f}" height="64" rx="32" fill="{PANEL2}" stroke="{LINE2}"/>'
                           f'<use href="#lg-{logo}" x="18" y="16"/>' + t(64, 40, name, "dm", 21, TEXT) + "</g>")
                x += w + 14
        span = x
        row = "".join(seq)
        frm, to = (0, -span) if k == 0 else (-span, 0)
        css.append(f"@keyframes r{k}{{from{{transform:translateX({frm:.1f}px)}}to{{transform:translateX({to:.1f}px)}}}}"
                   f".r{k}{{animation:r{k} {dur}s linear infinite}}")
        rows.append(f'<g class="r{k}">{row}<g transform="translate({span:.1f} 0)">{row}</g></g>')
    defs = (clip + "".join(logo_defs.values()) + '<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".07" stop-color="#fff"/><stop offset=".93" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="mk"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>')
    names = ", ".join(n for row in TOOLS for n, _, _ in row)
    body = frame + f'<g clip-path="url(#tc)"><g mask="url(#mk)">{"".join(rows)}</g></g>'
    return svg(W, H, f"Toolkit: {names}", "".join(css), body, defs, ("dm",))


# =================================================================== contact + footer
def button(label, sub, logo, logo_col=None):
    BW, BH = 590, 124
    css = ("@keyframes nud{0%,70%,100%{transform:translate(0,0)}80%{transform:translate(4px,-4px)}90%{transform:translate(0,0)}}"
           ".nud{animation:nud 3.5s ease-in-out infinite}")
    defs = BRAND + f'<clipPath id="bc"><rect width="{BW}" height="{BH}" rx="26"/></clipPath>'
    ax, ay = BW - 66, BH / 2
    body = (f'<rect x="1" y="1" width="{BW - 2}" height="{BH - 2}" rx="26" fill="{BG}" stroke="url(#brand)" stroke-width="1.6"/>'
            f'<rect x="28" y="30" width="64" height="64" rx="18" fill="{PANEL2}" stroke="{LINE2}"/>'
            + svg_logo(logo, 44, 46, 32, logo_col)
            + t(116, 60, label, "d", 30, TEXT, ls=-.6) + t(117, 90, sub, "m", 16, MUTED)
            + f'<circle cx="{ax}" cy="{ay}" r="30" fill="{PANEL2}" stroke="{LINE2}"/>'
            f'<g class="nud"><path d="M{ax - 8} {ay + 8} L{ax + 8} {ay - 8} M{ax - 5} {ay - 8} H{ax + 8} V{ay + 5}" '
            f'stroke="{TEXT}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return svg(BW, BH, f"{label}: {sub}", css, body, defs, ("d", "m"))


def website_button():
    BW, BH = 1200, 124
    css = ("@keyframes nud{0%,70%,100%{transform:translate(0,0)}80%{transform:translate(4px,-4px)}90%{transform:translate(0,0)}}"
           ".nud{animation:nud 3.5s ease-in-out infinite}"
           ".shine{animation:shine 6s linear infinite}@keyframes shine{from{transform:translateX(-300px)}to{transform:translateX(1500px)}}")
    defs = (BRAND + f'<clipPath id="wc"><rect width="{BW}" height="{BH}" rx="26"/></clipPath>'
            '<clipPath id="av"><circle cx="60" cy="62" r="32"/></clipPath>'
            '<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    ax, ay = BW - 66, BH / 2
    url = "kushwaha-pankaj.github.io"
    body = (f'<rect x="1" y="1" width="{BW - 2}" height="{BH - 2}" rx="26" fill="{BG}" stroke="url(#brand)" stroke-width="1.6"/>'
            f'<g clip-path="url(#wc)"><rect class="shine" y="0" width="260" height="{BH}" fill="url(#sh)"/></g>'
            f'<circle cx="60" cy="62" r="34" fill="url(#brand)"/>'
            + png_logo("avatar-small.jpg", 28, 30, 64, extra=' clip-path="url(#av)"')
            + t(116, 60, "My portfolio", "d", 30, TEXT, ls=-.6) + t(117, 90, url, "m", 16, MUTED)
            + t(ax - 48, 70, "Visit the site", "dm", 20, CYAN, "end")
            + f'<circle cx="{ax}" cy="{ay}" r="30" fill="{PANEL2}" stroke="{LINE2}"/>'
            f'<g class="nud"><path d="M{ax - 8} {ay + 8} L{ax + 8} {ay - 8} M{ax - 5} {ay - 8} H{ax + 8} V{ay + 5}" '
            f'stroke="{TEXT}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return svg(BW, BH, f"My portfolio: {url}", css, body, defs, ("d", "dm", "m"))


def footer():
    H = 300
    clip, frame = card(W, H, "fc")
    phrase = "Let’s build something"
    size = 150
    seq, x = [], 0
    while x < W + 900:
        seq.append(t(x, 168, phrase, "d", size, "none", ls=-4, extra=' stroke="#4A5178" stroke-width="1.8"'))
        x += measure(phrase, "d", size, -4) + 40
        seq.append(star(x + 40, 116, 34, "url(#brand)"))
        x += 120
    span = x
    row = "".join(seq)
    css = (RISE + f"@keyframes fm{{from{{transform:translateX(0)}}to{{transform:translateX(-{span:.1f}px)}}}}.fm{{animation:fm 48s linear infinite}}")
    ad, ab, ac = aurora(W, H, [(200, 300, 360, VIOLET, .3, 60, -20, 16), (1050, 0, 320, CYAN, .2, -40, 30, 19)], "fa")
    body = (frame + f'<g clip-path="url(#fc)">{ab}<g class="fm">{row}<g transform="translate({span:.1f} 0)">{row}</g></g>'
            f'<rect x="{PAD}" y="226" width="{W - 2 * PAD}" height="1" fill="{LINE2}"/>'
            + t(PAD, 262, "© 2026  PANKAJ KUSHWAHA", "m", 14, DIM, ls=2.2)
            + t(W - PAD, 262, "GENERATIVE AI ENGINEER  ·  BIRMINGHAM, UK", "m", 14, DIM, "end", 2.2)
            + f'<rect width="{W}" height="{H}" fill="url(#grain)"/></g>')
    return svg(W, H, "Let's build something", css + ac, body, clip + ad + BRAND + grain_pattern(), ("d", "m"))


if __name__ == "__main__":
    for old in OUT.glob("*.svg"):
        old.unlink()
    files = {
        "hero.svg": hero(),
        "intro.svg": intro(),
        "capabilities.svg": capabilities(),
        "card-mallow.svg": card_mallow(),
        "card-mascotty.svg": card_mascotty(),
        "card-farm.svg": card_farm(),
        "card-greenpoll.svg": card_greenpoll(),
        "toolkit.svg": toolkit(),
        "btn-email.svg": button("Email me", "kushwahapankaj1916@gmail.com", "gmail", "#EA4335"),
        "btn-linkedin.svg": button("LinkedIn", "in/kushwahapankaj", "linkedin"),
        "btn-website.svg": website_button(),
        "footer.svg": footer(),
        "fun-facts.svg": fun_facts(),
        "tile-dog.svg": tile_dog(),
        "tile-fishery.svg": tile_fishery(),
        "tile-replygenie.svg": tile_replygenie(),
    }
    for theme in ("dark", "light"):
        files[f"sub-earlier-{theme}.svg"] = subheader("Earlier", "experiments", "2024 — 2025  ·  WHERE IT STARTED", theme)
    heads = [("01", "What I", "do", "CAPABILITIES"), ("02", "Selected", "work", "PROJECTS"),
             ("03", "Tools I", "reach for", "TOOLKIT"), ("04", "A year of", "commits", "LAST 12 MONTHS"),
             ("05", "Say", "hello", "CONTACT")]
    for num, plain, acc, lab in heads:
        for theme in ("dark", "light"):
            files[f"h{num}-{theme}.svg"] = header(num, plain, acc, lab, theme)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"{name:22s} {len(content) / 1024:6.1f} KB")
