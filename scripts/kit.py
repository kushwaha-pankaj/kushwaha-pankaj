"""Shared design kit for the README SVGs: palette, embedded fonts, text
measuring, textures and small drawing helpers.

GitHub serves README images through a proxy that blocks scripts and any
external request, so fonts and logos are embedded as data URIs.
"""

import base64
import io
import random
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
LOGOS = HERE / "logos"

# ------------------------------------------------------------------ palette
BG = "#07080D"
PANEL = "#0D0F18"
PANEL2 = "#121522"
LINE = "#1C2032"
LINE2 = "#2A2F48"
TEXT = "#F3F4FA"
MUTED = "#A6ACC9"
DIM = "#6E7496"
VIOLET = "#8B7CFF"
CYAN = "#3DD6F5"
PINK = "#FF77C8"
AMBER = "#FFC35A"
GREEN = "#4ADE80"
RED = "#FF6B6B"
CREAM = "#F4F4F2"
INK = "#0F0F10"

# ------------------------------------------------------------------ fonts
# css class -> (font file, family name, fallback stack)
FACES = {
    "d": ("grotesk-700", "PKDisplay", "'Space Grotesk', 'Segoe UI', Arial, sans-serif"),
    "dm": ("grotesk-500", "PKDisplayM", "'Space Grotesk', 'Segoe UI', Arial, sans-serif"),
    "s": ("serif-italic", "PKSerif", "'Instrument Serif', Georgia, serif"),
    "b": ("inter-400", "PKBody", "Inter, 'Segoe UI', Arial, sans-serif"),
    "bs": ("inter-600", "PKBodyS", "Inter, 'Segoe UI', Arial, sans-serif"),
    "m": ("mono-500", "PKMono", "'JetBrains Mono', Menlo, Consolas, monospace"),
    "mb": ("mono-700", "PKMonoB", "'JetBrains Mono', Menlo, Consolas, monospace"),
}


@lru_cache(None)
def _font_b64(file):
    return base64.b64encode((FONTS / f"{file}.woff").read_bytes()).decode()


@lru_cache(None)
def _subset_b64(file, chars):
    """Cut a face down to the characters one SVG uses; fall back to the whole file."""
    try:
        from fontTools.subset import Options, Subsetter
        from fontTools.ttLib import TTFont
    except ImportError:
        return _font_b64(file)
    font = TTFont(FONTS / f"{file}.woff")
    opts = Options()
    opts.layout_features = ["kern", "liga", "calt"]
    opts.flavor = "woff"
    sub = Subsetter(opts)
    sub.populate(text=chars + " ")
    sub.subset(font)
    font.flavor = "woff"
    buf = io.BytesIO()
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def font_css(classes, chars=None):
    css = []
    for c in classes:
        file, fam, fallback = FACES[c]
        data = _subset_b64(file, chars) if chars else _font_b64(file)
        css.append(f"@font-face{{font-family:{fam};src:url(data:font/woff;base64,{data}) format('woff')}}")
        css.append(f".{c}{{font-family:{fam},{fallback}}}")
    if "s" in classes:
        css.append(".s{font-style:normal}")
    return "".join(css)


@lru_cache(None)
def _metrics(cls):
    from fontTools.ttLib import TTFont  # only needed when laying out text locally

    f = TTFont(FONTS / f"{FACES[cls][0]}.woff")
    return f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm


def measure(text, cls, size, ls=0.0):
    cmap, hmtx, upm = _metrics(cls)
    w = sum(hmtx[cmap.get(ord(ch), ".notdef")][0] for ch in text) * size / upm
    return w + ls * len(text)


def wrap(text, cls, size, width, ls=0.0):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if measure(trial, cls, size, ls) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ svg shell
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def svg(w, h, title, css, body, defs="", fonts=()):
    import html
    import re

    chars = "".join(sorted(set(html.unescape("".join(re.findall(r">([^<>]+)<", body + defs))))))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title>'
        f"<defs>{defs}</defs><style>{font_css(fonts, chars)}"
        "text{font-kerning:normal;text-rendering:geometricPrecision}"
        f"{css}</style>{body}</svg>"
    )


def t(x, y, s, cls, size, fill, anchor="start", ls=0, extra=""):
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"{a}{l}{extra}>{esc(s)}</text>'


# ------------------------------------------------------------------ textures
@lru_cache(None)
def _png_b64(kind, w, h, seed):
    from PIL import Image

    rnd = random.Random(seed)
    if kind == "grain":
        im = Image.new("LA", (w, h))
        im.putdata([(rnd.randrange(256), rnd.randrange(10, 34)) for _ in range(w * h)])
    else:  # colour noise, like the starting point of a diffusion sampler
        im = Image.new("RGB", (w, h))
        im.putdata([tuple(rnd.randrange(256) for _ in range(3)) for _ in range(w * h)])
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def grain_pattern(pid="grain", size=72, seed=1):
    return (
        f'<pattern id="{pid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">'
        f'<image width="{size}" height="{size}" href="data:image/png;base64,{_png_b64("grain", size, size, seed)}"/></pattern>'
    )


def colour_noise(x, y, w, h, cell=4, seed=2, cls="", extra=""):
    pw, ph = max(1, int(w // cell)), max(1, int(h // cell))
    c = f' class="{cls}"' if cls else ""
    return (
        f'<image{c} x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" style="image-rendering:pixelated"{extra} '
        f'href="data:image/png;base64,{_png_b64("colour", pw, ph, seed)}"/>'
    )


def png_logo(name, x, y, size, cls="", extra=""):
    b = base64.b64encode((LOGOS / name).read_bytes()).decode()
    mime = "jpeg" if name.endswith(".jpg") else "png"
    c = f' class="{cls}"' if cls else ""
    return f'<image{c} x="{x}" y="{y}" width="{size}" height="{size}" href="data:image/{mime};base64,{b}"{extra}/>'


def svg_logo(name, x, y, size, color=None, replace=None, lid=None):
    raw = (LOGOS / f"{name}.svg").read_text()
    if color:  # single-path Simple Icons: give the path its brand colour
        raw = raw.replace("<svg ", f'<svg fill="{color}" ', 1)
    for a, b in (replace or {}).items():
        raw = raw.replace(a, b)
    b64 = base64.b64encode(raw.encode()).decode()
    i = f' id="{lid}"' if lid else ""
    return f'<image{i} x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{b64}"/>'


# ------------------------------------------------------------------ helpers
def star(cx, cy, r, fill, cls="", extra=""):
    """The brand mark: a 2x2 cluster of pixels, one of them breaking away like noise."""
    s, g = r * 0.72, r * 0.2
    q = s * 0.62
    rr = s * 0.22
    x0, y0 = cx - g / 2 - s, cy - g / 2 - s + s * .18
    sq = [(x0, y0, s), (x0, cy + g / 2 + s * .18, s), (cx + g / 2, cy + g / 2 + s * .18, s),
          (cx + g / 2 + s * .28, y0 - s * .36, q)]
    c = f' class="{cls}"' if cls else ""
    body = "".join(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{w:.1f}" rx="{rr * w / s:.1f}"/>' for x, y, w in sq)
    return f'<g{c} fill="{fill}"{extra}>{body}</g>'


def blink_keyframes(name, windows):
    """opacity 1 inside the given (start%, end%) windows, 0 elsewhere."""
    frames = {0: 0}
    for a, b in windows:
        frames[a] = 1
        frames[b] = 0 if b < 100 else 1
    frames.setdefault(100, 0)
    body = "".join(f"{p}%{{opacity:{v}}}" for p, v in sorted(frames.items()))
    return f"@keyframes {name}{{{body}}}"


def gradient(gid, stops, x2=1, y2=0, extra=""):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{gid}" x1="0" y1="0" x2="{x2}" y2="{y2}"{extra}>{s}</linearGradient>'


BRAND = gradient("brand", [(0, PINK), (0.5, VIOLET), (1, CYAN)])


def aurora(w, h, blobs, prefix="au"):
    """Soft drifting colour fields: (cx, cy, r, colour, opacity, dx, dy, seconds)."""
    defs, body, css = [], [], []
    for i, (cx, cy, r, col, op, dx, dy, sec) in enumerate(blobs):
        gid = f"{prefix}{i}"
        defs.append(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
                    f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
        css.append(f"@keyframes {gid}k{{0%{{transform:translate(0,0)}}50%{{transform:translate({dx}px,{dy}px)}}100%{{transform:translate(0,0)}}}}"
                   f".{gid}k{{animation:{gid}k {sec}s ease-in-out infinite}}")
        body.append(f'<circle class="{gid}k" cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>')
    return "".join(defs), "".join(body), "".join(css)
