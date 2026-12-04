"""One-off: turn the Google Fonts sources into small static WOFF subsets.

GitHub shows README images through a proxy that blocks web-font requests,
so the SVGs embed these files as data URIs. Each face is cut to Latin
basics plus a few symbols, which keeps every SVG light.

    python scripts/make_fonts.py <dir with the downloaded .ttf files>

Fonts (all SIL Open Font License): Space Grotesk, Instrument Serif, Inter,
JetBrains Mono.
"""

import sys
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SRC = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent / "fonts"
OUT.mkdir(exist_ok=True)

CHARS = "".join(chr(c) for c in range(0x20, 0x7F)) + "·•✓→↗←—–’‘“”×°…"

FACES = {
    "grotesk-700": ("SpaceGroteskwght.ttf", {"wght": 700}),
    "grotesk-500": ("SpaceGroteskwght.ttf", {"wght": 500}),
    "serif-italic": ("InstrumentSerif-Italic.ttf", None),
    "inter-400": ("Interopsz,wght.ttf", {"wght": 400, "opsz": 18}),
    "inter-600": ("Interopsz,wght.ttf", {"wght": 600, "opsz": 18}),
    "mono-500": ("JetBrainsMonowght.ttf", {"wght": 500}),
    "mono-700": ("JetBrainsMonowght.ttf", {"wght": 700}),
}

for name, (src, axes) in FACES.items():
    font = TTFont(SRC / src)
    if axes:
        font = instantiateVariableFont(font, axes)
    opts = Options()
    opts.layout_features = ["kern", "liga", "calt"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    opts.flavor = "woff"
    sub = Subsetter(opts)
    sub.populate(text=CHARS)
    sub.subset(font)
    font.flavor = "woff"
    path = OUT / f"{name}.woff"
    font.save(path)
    print(f"{path.name:20s} {path.stat().st_size / 1024:5.1f} KB")
