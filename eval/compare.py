"""Compare the same eval on two cards: results/*.jsonl (GTX 1650 Ti, yogagpu) and results/3050oem/*.jsonl (RTX 3050).

python3 eval/compare.py     (writes results/3050oem/COMPARE.md)
"""

import collections
import json
import os
import statistics

from scipy.stats import fisher_exact

from summary import KINDS, kind

SETTINGS = [
    (m + s, m.upper(), d)
    for m in ("e2b", "e4b")
    for s, d in (
        ("", "hello world (2 tools)"),
        ("-retry", "+ retry empty turns"),
        ("-retry-difftool", "+ retry + get_time_difference"),
    )
]


def load(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh]


HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
CARDS = [("GTX 1650 Ti", RES), ("RTX 3050", os.path.join(RES, "3050oem"))]

R = {
    (c, k): load(os.path.join(d, k + ".jsonl"))
    for c, d in CARDS
    for k, _, _ in SETTINGS
}


def med(v):
    return statistics.median(r["wall_s"] for r in v)


def passed(v):
    return sum(r["pass"] for r in v)


out = [
    "# GTX 1650 Ti vs RTX 3050",
    "",
    "Same serve.sh flags, llama.cpp build and GGUF files; 10 cases x 20 runs = 200 runs per cell.",
    "",
    "| Setting | Model | 1650 Ti passed | 3050 passed | Fisher p | 1650 Ti median s | 3050 median s | 1650 Ti / 3050 |",
    "| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
]
for k, m, d in SETTINGS:
    a, b = R[("GTX 1650 Ti", k)], R[("RTX 3050", k)]
    pa, pb = passed(a), passed(b)
    p = fisher_exact([[pa, len(a) - pa], [pb, len(b) - pb]])[1]
    out.append(
        f"| {d} | {m} | {pa}/{len(a)} | {pb}/{len(b)} | {p:.3g} | {med(a):.2f} | {med(b):.2f} | {med(a) / med(b):.2f}x |"
    )
cases = list(dict.fromkeys(r["case"] for r in R[("RTX 3050", "e2b")]))
out += [
    "",
    "Median seconds per case, by case (1650 Ti / 3050), + retry + get_time_difference:",
    "",
    "| Model | " + " | ".join(cases) + " |",
    "| :--- | " + " | ".join("---:" for _ in cases) + " |",
]
for m in ("e2b", "e4b"):
    k = m + "-retry-difftool"
    cells = []
    for c in cases:
        a = [r for r in R[("GTX 1650 Ti", k)] if r["case"] == c]
        b = [r for r in R[("RTX 3050", k)] if r["case"] == c]
        cells.append(f"{med(a):.2f} / {med(b):.2f}")
    out.append(f"| {m.upper()} | " + " | ".join(cells) + " |")
out += [
    "",
    "Failures by kind on the RTX 3050:",
    "",
    "| Setting | Model | " + " | ".join(KINDS) + " |",
    "| :--- | :--- | " + " | ".join("---:" for _ in KINDS) + " |",
]
for k, m, d in SETTINGS:
    c = collections.Counter(kind(r) for r in R[("RTX 3050", k)] if not r["pass"])
    out.append(f"| {d} | {m} | " + " | ".join(str(c[x]) for x in KINDS) + " |")
with open(os.path.join(RES, "3050oem", "COMPARE.md"), "w") as fh:
    fh.write("\n".join(out) + "\n")
print("\n".join(out))
