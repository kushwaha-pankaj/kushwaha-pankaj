"""Renders the last year of GitHub contributions as a denoising animation.

The grid starts as flickering noise and resolves, in waves, into the real
contribution calendar, the way a diffusion sampler walks from t=1000 to t=0.
Standard library only. Needs a token in GITHUB_TOKEN (any token can read
public contribution data).

    python scripts/contrib_denoise.py --user kushwaha-pankaj --out dist/contrib-denoise.svg
"""

import argparse
import datetime as dt
import json
import os
import random
import urllib.request
from pathlib import Path

from build_assets import (AMBER, BG, CYAN, DIM, LINE, MUTED, PINK, TEXT, VIOLET, GREEN,
                          dots_pattern, panel, svg)

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""

LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
COLOURS = ["#161A2C", "#3B2F73", "#6D4FD8", "#3FA9E0", CYAN]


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
        if d["contributionCount"] > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
        if busiest is None or d["contributionCount"] > busiest["contributionCount"]:
            busiest = d
    return longest, busiest


def render(cal, today):
    rnd = random.Random(today.toordinal())
    W, H, CYC = 1200, 330, 10
    cell, step = 15, 19
    weeks = cal["weeks"]
    x0 = (W - len(weeks) * step + (step - cell)) / 2
    y0 = 96

    css = [
        ".fl{animation:fl 1.2s steps(2,end) infinite}@keyframes fl{0%{opacity:.9}50%{opacity:.3}100%{opacity:.9}}",
        f".rv{{opacity:0;animation:rv {CYC}s ease infinite both}}"
        "@keyframes rv{0%{opacity:0}4%{opacity:1}80%{opacity:1}86%,100%{opacity:0}}",
        f".bar{{transform-box:fill-box;transform-origin:left;animation:bar {CYC}s cubic-bezier(.3,.6,.2,1) infinite}}"
        "@keyframes bar{0%{transform:scaleX(0)}42%,84%{transform:scaleX(1)}100%{transform:scaleX(0)}}",
        f".tk{{opacity:0}}.tk1{{animation:tk {CYC}s steps(1,end) infinite}}@keyframes tk{{0%{{opacity:1}}6%,100%{{opacity:0}}}}"
        f".tk0{{animation:tk0 {CYC}s steps(1,end) infinite}}@keyframes tk0{{0%{{opacity:0}}42%{{opacity:1}}84%,100%{{opacity:0}}}}",
    ]
    noise_cols = COLOURS[1:] + [PINK, AMBER, "#2A2E48"]
    noise, real, months = [], [], []
    last_month = None
    for w, week in enumerate(weeks):
        for day in week["contributionDays"]:
            r = day["weekday"]
            x, y = x0 + w * step, y0 + r * step
            noise.append(f'<rect class="fl" style="animation-delay:{rnd.uniform(0, 1.2):.2f}s" x="{x:.1f}" y="{y}" '
                         f'width="{cell}" height="{cell}" rx="3.5" fill="{rnd.choice(noise_cols)}"/>')
            # denoising schedule: coarse waves from left to right, with jitter
            d = .3 + (w / len(weeks)) * 2.8 + rnd.uniform(0, 1.2)
            real.append(f'<rect class="rv" style="animation-delay:{d:.2f}s" x="{x:.1f}" y="{y}" width="{cell}" '
                        f'height="{cell}" rx="3.5" fill="{COLOURS[LEVEL[day["contributionLevel"]]]}"/>')
            if r == 0 or w == 0:
                m = day["date"][:7]
                if m != last_month and day["date"][8:10] <= "07":
                    months.append(f'<text class="mono" x="{x:.1f}" y="{y0 - 14}" font-size="12" fill="{DIM}">'
                                  f'{dt.date.fromisoformat(day["date"]).strftime("%b")}</text>')
                last_month = m

    steps = [1000, 750, 500, 250]
    counter = [f'<text class="mono tk tk1" style="animation-delay:{i * .6:.1f}s" x="{W - 56}" y="58" text-anchor="end" '
               f'font-size="14" fill="{MUTED}">t = {s:>4}</text>' for i, s in enumerate(steps)]
    counter.append(f'<text class="mono tk tk0" x="{W - 56}" y="58" text-anchor="end" font-size="14" fill="{GREEN}">t = 0  ✓</text>')

    days = [d for wk in weeks for d in wk["contributionDays"]]
    longest, busiest = stats(days)
    total = cal["totalContributions"]
    lx = W - 56 - 40 - 5 * 18
    legend = "".join(f'<rect x="{lx + i * 18}" y="270" width="13" height="13" rx="3" fill="{c}"/>' for i, c in enumerate(COLOURS))
    defs = (dots_pattern("d5", 22) + f'<clipPath id="cc"><rect width="{W}" height="{H}" rx="26"/></clipPath>'
            f'<linearGradient id="pb" x1="0" x2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{VIOLET}"/>'
            f'<stop offset="1" stop-color="{CYAN}"/></linearGradient>')
    body = (
        panel(W, H) + f'<g clip-path="url(#cc)"><rect width="{W}" height="{H}" fill="url(#d5)"/>'
        + f'<text class="mono" x="56" y="58" font-size="14" fill="{MUTED}"><tspan fill="{VIOLET}">sample</tspan>'
          f'(github.contributions, window="12 months")</text>'
        + "".join(counter) + "".join(months) + "".join(noise) + "".join(real)
        + f'<rect x="56" y="246" width="{W - 112}" height="3" rx="1.5" fill="{LINE}"/>'
        + f'<rect class="bar" x="56" y="246" width="{W - 112}" height="3" rx="1.5" fill="url(#pb)"/>'
        + f'<text x="56" y="283" font-size="19" font-weight="600" fill="{TEXT}">{total:,} contributions in the last year</text>'
        + f'<text class="mono" x="56" y="308" font-size="13" fill="{MUTED}">longest streak {longest} days  ·  '
          f'busiest day {dt.date.fromisoformat(busiest["date"]).strftime("%-d %b")} ({busiest["contributionCount"]})  ·  '
          f'resampled {today.strftime("%-d %b %Y")}</text>'
        + f'<text class="mono" x="{lx - 8}" y="281" text-anchor="end" font-size="12" fill="{DIM}">less</text>'
        + legend
        + f'<text class="mono" x="{lx + 5 * 18 + 4}" y="281" font-size="12" fill="{DIM}">more</text>'
        + "</g>"
    )
    return svg(W, H, f"{total} GitHub contributions in the last year, shown as a denoising animation", "".join(css), body, defs)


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
