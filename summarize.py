"""Recompute HTTP throughput from the published timing rows."""
import csv
from pathlib import Path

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
