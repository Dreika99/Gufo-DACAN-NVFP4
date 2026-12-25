"""Recompute the t12 head-to-head from numeric, per-request timings."""
import csv
from pathlib import Path
from statistics import median

with Path(__file__).with_name("matched.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

models = {"nv": "DACAN", "q8": "Swift Q8_0"}
assert len(rows) == 72
assert all(int(r["cached_tokens"]) == 0 for r in rows)
runs = {m: [r for r in rows if r["model"] == m] for m in models}
assert [int(r["index"]) for r in runs["nv"]] == list(range(36))
for a, b in zip(runs["nv"], runs["q8"], strict=True):
    assert all(a[k] == b[k] for k in ("suite", "index", "category", "prompt_tokens"))


def result(mode, suite, russian=False):
    group = [r for r in runs[mode] if r["suite"] == suite
             and (not russian or r["category"] == "ru")]
    assert len(group) == (2 if russian else 12 if suite == "mix" else 8)
    tokens = sum(int(r["completion_tokens"]) for r in group)
    wall = sum(float(r["wall_seconds"]) for r in group)
    return tokens / wall, tokens, wall


def prefill(mode, category):
    group = [r for r in runs[mode] if r["category"] == category]
    assert len(group) == 3 and len({r["prompt_tokens"] for r in group}) == 1
    return (int(group[0]["prompt_tokens"]),
            median(float(r["prefill_tps"]) for r in group),
            median(float(r["ttft_ms"]) for r in group))


sizes = ("pp384", "pp1536", "pp4096", "pp8192")
if __name__ == "__main__":
    for key, name in models.items():
        print(name)
        for suite in ("mix", "think"):
            rate, n, seconds = result(key, suite)
            print(f"{suite} {rate:.2f} tok/s, {n} tokens, {seconds:.2f} s, "
                  f"RU {result(key, suite, True)[0]:.2f} tok/s")
        c = runs[key][3]
        print("Control", c["prompt_tokens"], c["prefill_tps"], c["ttft_ms"], c["control_ok"])
        for size in sizes:
            n, rate, ms = prefill(key, size)
            print(f"{n} tokens, {rate:.1f} input tok/s, first token {ms:.1f} ms")
