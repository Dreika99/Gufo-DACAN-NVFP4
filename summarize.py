"""Report HTTP output throughput, server prefill rates and first-token latency."""
import csv
from pathlib import Path
from statistics import median

with Path(__file__).with_name("measurements.csv").open(encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

modes = ("DFlash2 Q4_K_M", "DFlash2 Q6_K", "MTP Q8_0", "Direct")
assert len(rows) == 64 and {r["mode"] for r in rows} == set(modes)
print("Mode               Mix    High      RU RU High")
for mode in modes:
    values = []
    for suite, russian in [("mix", False), ("think", False), ("mix", True), ("think", True)]:
        group = [r for r in rows if r["mode"] == mode and r["suite"] == suite
                 and (not russian or r["category"] == "ru")]
        if suite == "think" and mode in ("Direct", "DFlash2 Q6_K"):
            assert not group
            values.append("—")
            continue
        assert len(group) == (2 if russian else 12 if suite == "mix" else 8)
        assert len({r["index"] for r in group}) == len(group)
        tokens = sum(int(r["completion_tokens"]) for r in group)
        seconds = sum(float(r["wall_seconds"]) for r in group)
        values.append(f"{tokens / seconds:.2f}")
    print(f"{mode:15}", " ".join(v.rjust(7) for v in values))

with Path(__file__).with_name("prefill.csv").open(encoding="utf-8") as f:
    prefill = list(csv.DictReader(f))

def key(row):
    return row["mode"], row["suite"], row["index"]

short = [r for r in prefill if r["suite"] in ("mix", "think")]
assert sorted(map(key, short)) == sorted(map(key, rows))
assert len(prefill) == len(set(map(key, prefill))) == 70
assert all(int(r["cached_tokens"]) == 0 and r["prompt_tokens"] == r["prefill_tokens"]
           and float(r["prefill_tps"]) > 0 and float(r["ttft_ms"]) > 0 for r in prefill)
print("\nPrefill (input tokens/s) and server time to first token")
print("Mode               1,572   TTFT ms   Mix p50  High p50")
for mode in modes:
    control, = [r for r in prefill if key(r) == (mode, "check", "3")]
    assert int(control["prompt_tokens"]) == 1572
    medians = []
    for suite in ("mix", "think"):
        rates = [float(r["prefill_tps"]) for r in short if r["mode"] == mode and r["suite"] == suite]
        medians.append(f"{median(rates):.1f}" if rates else "—")
    print(f"{mode:15} {float(control['prefill_tps']):7,.1f} {control['ttft_ms']:>9} "
          f"{medians[0]:>9} {medians[1]:>9}")
for run in ("1", "2"):
    r, = [r for r in prefill if key(r) == (modes[0], "hermes", run)]
    assert int(r["prompt_tokens"]) == 3365
    print(f"Hermes {run} (3,365 tokens)  {float(r['prefill_tps']):,.1f} tok/s  {r['ttft_ms']} ms")

with Path(__file__).with_name("reference.csv").open(encoding="utf-8") as f:
    reference = list(csv.DictReader(f))
assert len(reference) == 68
print("\nEarlier Gufo 0.45.0 build (nv4), DFlash2 Q4_K_M")
print("Series   Model          Mix    High      RU RU High   Prefill   TTFT ms  Control")
for series in ("full", "reverse"):
    for model in ("DACAN nv4", "Swift Q8_0"):
        subset = [r for r in reference if (r["series"], r["model"]) == (series, model)]
        control, = [r for r in subset if r["suite"] == "check"]
        assert control["prompt_tokens"] == "1572" and control["cached_tokens"] == "0"
        values = []
        for suite, russian in [("mix", False), ("think", False), ("mix", True), ("think", True)]:
            group = [r for r in subset if r["suite"] == suite and (not russian or r["category"] == "ru")]
            if series == "reverse" and suite == "think":
                assert not group
                values.append("—")
                continue
            assert len(group) == (2 if russian else 12 if suite == "mix" else 8)
            tokens = sum(int(r["completion_tokens"]) for r in group)
            seconds = sum(float(r["wall_seconds"]) for r in group)
            values.append(f"{tokens / seconds:.2f}")
        print(f"{series:8} {model:10}", " ".join(v.rjust(7) for v in values),
              f"{float(control['prefill_tps']):9,.1f} {control['ttft_ms']:>9}  {control['control_ok']}")
