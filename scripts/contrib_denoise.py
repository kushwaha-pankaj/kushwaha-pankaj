"""Renders the last year of GitHub contributions as a denoising animation.

The grid starts as flickering colour noise and resolves, in waves, into the
real contribution calendar, the way a diffusion sampler walks from t=1000
to t=0. Standard library only (fontTools is used if present, to shrink the
embedded fonts). Needs a token in GITHUB_TOKEN.

    python scripts/contrib_denoise.py --user kushwaha-pankaj --out dist/contrib-denoise.svg
"""

import argparse
import datetime as dt
import json
import os
import random
import urllib.request
from pathlib import Path

from kit import AMBER, BG, BRAND, CYAN, DIM, GREEN, LINE, LINE2, MUTED, PINK, TEXT, VIOLET, blink_keyframes, svg, t

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""

LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COLOURS = ["#151827", "#36296E", "#6A4FE0", "#3BA7E6", CYAN]


def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "contrib-denoise"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def stats(days):
    run, longest, busiest = 0, 0, None
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        longest = max(longest, run)
        if busiest is None or d["contributionCount"] > busiest["contributionCount"]:
            busiest = d
    return longest, busiest


def render(cal, today):
    rnd = random.Random(today.toordinal())
    W, H, C = 1200, 440, 11
    PAD = 56
    cell, step = 16, 20
    weeks = cal["weeks"]
    x0 = (W - (len(weeks) * step - (step - cell))) / 2
    y0 = 118

    css = [
        ".fl{animation:fl 1.2s steps(2,end) infinite}@keyframes fl{0%{opacity:.95}50%{opacity:.35}100%{opacity:.95}}",
        f".rv{{opacity:0;animation:rv {C}s ease infinite both}}"
        "@keyframes rv{0%{opacity:0;transform:scale(.4)}4%{opacity:1;transform:scale(1)}82%{opacity:1;transform:scale(1)}88%,100%{opacity:0}}",
        ".rv{transform-box:fill-box;transform-origin:center}",
        f".bar{{transform-box:fill-box;transform-origin:left;animation:bar {C}s cubic-bezier(.3,.6,.2,1) infinite}}"
        "@keyframes bar{0%{transform:scaleX(0)}44%,84%{transform:scaleX(1)}100%{transform:scaleX(0)}}",
    ]
    noise_cols = COLOURS[1:] + [PINK, AMBER, "#2A2E48", VIOLET]
    noise, real, months = [], [], []
    last = None
    for w, week in enumerate(weeks):
        for day in week["contributionDays"]:
            r = day["weekday"]
            x, y = x0 + w * step, y0 + r * step
            noise.append(f'<rect class="fl" style="animation-delay:{rnd.uniform(0, 1.2):.2f}s" x="{x:.1f}" y="{y}" '
                         f'width="{cell}" height="{cell}" rx="4" fill="{rnd.choice(noise_cols)}"/>')
            d = .3 + (w / len(weeks)) * 3.2 + rnd.uniform(0, 1.3)
            real.append(f'<rect class="rv" style="animation-delay:{d:.2f}s" x="{x:.1f}" y="{y}" width="{cell}" '
                        f'height="{cell}" rx="4" fill="{COLOURS[LEVEL[day["contributionLevel"]]]}"/>')
            m = day["date"][:7]
            if m != last and day["date"][8:10] <= "07":
                months.append(t(x, y0 - 18, dt.date.fromisoformat(day["date"]).strftime("%b").upper(), "m", 13, DIM, ls=1.5))
            last = m

    windows = [[(0, 9), (88, 100)], [(9, 18)], [(18, 27)], [(27, 36)], [(36, 44)], [(44, 88)]]
    labels = ["t = 1000", "t = 750", "t = 500", "t = 250", "t = 50", "t = 0  ✓"]
    counter = []
    for k, (lab, win) in enumerate(zip(labels, windows)):
        css.append(blink_keyframes(f"c{k}", win) + f".c{k}{{opacity:0;animation:c{k} {C}s steps(1,end) infinite}}")
        counter.append(f'<g class="c{k}">' + t(W - PAD, 66, lab, "mb", 16, GREEN if k == 5 else MUTED, "end") + "</g>")

    days = [d for wk in weeks for d in wk["contributionDays"]]
    longest, busiest = stats(days)
    total = cal["totalContributions"]
    lx = W - PAD - 40 - 5 * 22
    legend = "".join(f'<rect x="{lx + i * 22}" y="{H - 82}" width="16" height="16" rx="4" fill="{c}"/>' for i, c in enumerate(COLOURS))
    by = y0 + 7 * step + 22
    facts = [(f"{total:,}", "CONTRIBUTIONS"), (f"{longest}", "DAY BEST STREAK"),
             (f"{busiest['contributionCount']}", f"ON {dt.date.fromisoformat(busiest['date']).strftime('%-d %b').upper()}, BUSIEST DAY")]
    fx, fs = PAD, []
    for v, lab in facts:
        fs.append(t(fx, H - 62, v, "d", 38, TEXT, ls=-1) + t(fx, H - 34, lab, "m", 13, DIM, ls=2))
        fx += max(len(v) * 24, len(lab) * 9.6) + 48
    defs = BRAND + f'<clipPath id="cc"><rect width="{W}" height="{H}" rx="28"/></clipPath>'
    body = (
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="28" fill="{BG}" stroke="{LINE}"/>'
        f'<g clip-path="url(#cc)">'
        + t(PAD, 66, "sample", "m", 16, VIOLET) + t(PAD + 60, 66, '(github.contributions, window="12 months")', "m", 16, MUTED)
        + "".join(counter) + "".join(months) + "".join(noise) + "".join(real)
        + f'<rect x="{PAD}" y="{by}" width="{W - 2 * PAD}" height="2" rx="1" fill="{LINE2}"/>'
        + f'<rect class="bar" x="{PAD}" y="{by}" width="{W - 2 * PAD}" height="2" rx="1" fill="url(#brand)"/>'
        + "".join(fs)
        + t(lx - 10, H - 69, "LESS", "m", 12, DIM, "end", 1.5) + legend + t(lx + 5 * 22 + 4, H - 69, "MORE", "m", 12, DIM, ls=1.5)
        + t(W - PAD, H - 34, f"RESAMPLED {today.strftime('%-d %b %Y').upper()}", "m", 12, DIM, "end", 1.5)
        + "</g>"
    )
    return svg(W, H, f"{total} GitHub contributions in the last year, shown as a denoising animation",
               "".join(css), body, defs, ("d", "m", "mb"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    ap.add_argument("--out", default="dist/contrib-denoise.svg")
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN")
    cal = fetch(args.user, token)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(cal, dt.date.today()), encoding="utf-8")
    print(f"wrote {out} ({cal['totalContributions']} contributions)")
