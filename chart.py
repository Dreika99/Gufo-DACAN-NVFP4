"""Rebuild results.svg from the two matched series with Python 3.10+."""
import csv
from html import escape
from pathlib import Path
from statistics import median
from compare import result, prefill, sizes

here = Path(__file__).parent
old = list(csv.DictReader((here / "matched-t12.csv").open()))
green, gold, slate, white, dim = "#6ef2c0", "#ffc985", "#8197c6", "#f0f7ff", "#adc3dc"
svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="1220" viewBox="0 0 1440 1220" role="img" aria-labelledby="title desc">
<title id="title">DACAN NVFP4 and Swift Q8 on Gufo t17</title>
<desc id="desc">Mixed and high output rates, uncached prompt processing at four lengths and time to first token. See README for the underlying tables.</desc>
<defs><linearGradient id="sky" x2="1" y2="1"><stop stop-color="#122d42"/><stop offset="1" stop-color="#080f21"/></linearGradient>
<path id="star" d="M0 -14 Q2 -2 12 0 Q2 2 0 14 Q-2 2 -12 0 Q-2 -2 0 -14" fill="#ffc985"/></defs>
<rect width="1440" height="1220" fill="url(#sky)"/>
<g font-family="Arial,Helvetica,sans-serif">''']


def text(x, y, value, size=24, color=white, weight=400, anchor="start"):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def rect(x, y, w, h, color, radius=6):
    svg.append(f'<rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{radius}" fill="{color}"/>')


def bar(x, y, value, maximum, width, color, digits=1):
    w = width * value / maximum
    rect(x, y, width, 16, "#263e56")
    rect(x, y, w, 16, color)
    text(x + width + 120, y + 16, f"{value:,.{digits}f}", 24, color, 700, "end")


for x, y, z in [(1310, 76, 1.6), (1354, 48, .7), (1270, 43, .5), (1353, 110, .9)]:
    svg.append(f'<use href="#star" transform="translate({x} {y}) scale({z})"/>')
text(60, 58, "DREIKA   /   NEW YEAR EDITION      •      GUFO 0.45.0  +  t17", 21, gold, 700)
text(58, 130, "DACAN NVFP4 on Strix Halo", 63, white, 700)
text(60, 178, "Qwen4 35B-A3B    /    Ryzen AI Max+ PRO 495    /    128 GB    /    DFlash2 Q4_K_M", 25, dim)
for x, label, color in [(62, "DACAN  •  t17", green), (384, "Swift Q8_0  •  t17", gold), (804, "DACAN  •  t12 baseline", slate)]:
    rect(x, 224, 29, 16, color)
    text(x + 43, 241, label, 24, color, 700)
rect(46, 276, 1348, 226, "#102238", 22)
text(77, 324, "Generation", 33, white, 700)
text(1360, 323, "Output tokens/s   ·   total tokens ÷ HTTP time", 23, dim, anchor="end")
for x, suite, label in [(78, "mix", "Mixed   /   12 prompts"), (754, "think", "High reasoning   /   8 prompts")]:
    text(x, 377, label, 25, dim)
    for i, (model, color) in enumerate([("nv", green), ("q8", gold)]):
        bar(x, 406 + i * 41, result(model, suite)[0], 165, 436, color, 2)
rect(46, 524, 1348, 514, "#102238", 22)
text(77, 575, "Uncached prefill", 33, white, 700)
text(1360, 574, "Input tokens/s   ·   median of 3 runs", 23, dim, anchor="end")
for i, category in enumerate(sizes):
    n, v, t = prefill("nv", category)
    _, q, qt = prefill("q8", category)
    prior = median(float(r["prefill_tps"]) for r in old if r["category"] == category and r["model"] == "nv")
    y = 614 + i * 106
    text(78, y + 33, f"{n:,}", 29, white, 700)
    text(78, y + 60, "tokens", 21, dim)
    for j, (rate, color) in enumerate([(v, green), (q, gold), (prior, slate)]):
        bar(232, y + j * 28, rate, 4600, 774, color)
    text(1357, y + 34, f"{100 * (v / q - 1):+.1f}%", 30, green if v > q else gold, 700, "end")
    text(1357, y + 62, "vs Swift", 21, dim, anchor="end")
text(62, 1095, f"First token at {n:,} input tokens", 28, white, 700)
text(610, 1095, f"DACAN  {t:,.1f} ms", 27, green, 700)
text(1025, 1095, f"Swift  {qt:,.1f} ms", 27, gold, 700)
text(62, 1150, "One client   •   262K context   •   greedy decoding   •   synthetic digit prompts for prefill", 22, dim)
text(62, 1190, "Independent community patch   /   github.com/Dreika99/Gufo-DACAN-NVFP4", 21, dim)
(here / "results.svg").write_text("\n".join(svg + ["</g></svg>\n"]))
