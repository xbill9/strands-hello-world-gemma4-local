"""Write results/RESULTS.md from results/*.jsonl: pass counts per model and setting, failure kinds, Fisher tests.

python3 eval/report.py
"""

import collections
import json
import os

from scipy.stats import fisher_exact

from summary import KINDS, kind

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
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


R = {k: load(os.path.join(RES, k + ".jsonl")) for k, _, _ in SETTINGS}
cases = list(dict.fromkeys(r["case"] for r in R["e2b"]))
ok = {k: sum(r["pass"] for r in v) for k, v in R.items()}
out = [
    "# Results",
    "",
    "Each setting: 10 cases x 20 runs = 200 runs, each a new Strands Agent, scored by code (eval/run_eval.py).",
    "",
    "| Setting | Model | Passed | " + " | ".join(cases) + " | Median s per case |",
    "| :--- | :--- | ---: | " + " | ".join("---:" for _ in cases) + " | ---: |",
]
for k, m, d in SETTINGS:
    v = R[k]
    per = [sum(r["pass"] for r in v if r["case"] == c) for c in cases]
    w = sorted(r["wall_s"] for r in v)
    out.append(
        f"| {d} | {m} | {ok[k]}/{len(v)} | "
        + " | ".join(map(str, per))
        + f" | {w[len(w) // 2]:.2f} |"
    )
out += [
    "",
    "Failures by kind:",
    "",
    "| Setting | Model | " + " | ".join(KINDS) + " |",
    "| :--- | :--- | " + " | ".join("---:" for _ in KINDS) + " |",
]
for k, m, d in SETTINGS:
    c = collections.Counter(kind(r) for r in R[k] if not r["pass"])
    out.append(f"| {d} | {m} | " + " | ".join(str(c[x]) for x in KINDS) + " |")
out += [
    "",
    "Fisher exact test, two-sided, on passed / failed runs. The 20 runs of a case share its question, so the 200 runs are not fully independent: read the p values as a guide.",
    "",
]
for a, b in [
    ("e2b", "e4b"),
    ("e2b-retry", "e4b-retry"),
    ("e2b-retry-difftool", "e4b-retry-difftool"),
    ("e2b-retry", "e2b"),
    ("e4b-retry", "e4b"),
    ("e2b-retry-difftool", "e2b-retry"),
    ("e4b-retry-difftool", "e4b-retry"),
]:
    p = fisher_exact([[ok[a], len(R[a]) - ok[a]], [ok[b], len(R[b]) - ok[b]]])[1]
    out.append(f"- {a} {ok[a]}/{len(R[a])} vs {b} {ok[b]}/{len(R[b])}: p = {p:.3g}")
with open(os.path.join(RES, "RESULTS.md"), "w") as fh:
    fh.write("\n".join(out) + "\n")
print("\n".join(out))
