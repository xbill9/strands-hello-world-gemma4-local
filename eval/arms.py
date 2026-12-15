"""E4B on the RTX 3050, four arms: weights (xbill9 exact Q4_0 repack, Google's QAT Q4_0 GGUF) x drafter (none, QAT assistant).

python3 eval/arms.py     (writes results/3050oem/ARMS.md)
"""

import collections
import json
import os
import statistics

from scipy.stats import fisher_exact

from summary import KINDS, kind

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results", "3050oem")
# repack + drafter is the main E4B run, results/3050oem/e4b*.jsonl
ARMS = {
    "repack-none": "e4b-repack-none",
    "repack-q4x": "e4b",
    "google-none": "e4b-google-none",
    "google-q4x": "e4b-google-q4x",
}
SETTINGS = [
    ("", "hello world (2 tools)"),
    ("-retry", "+ retry empty turns"),
    ("-retry-difftool", "+ retry + get_time_difference"),
]


def load(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh]


R = {
    (a, s): load(os.path.join(RES, f + s + ".jsonl"))
    for a, f in ARMS.items()
    for s, _ in SETTINGS
}


def ok(v):
    return sum(r["pass"] for r in v)


def p(a, b):
    return fisher_exact([[ok(a), len(a) - ok(a)], [ok(b), len(b) - ok(b)]])[1]


out = [
    "# E4B on the RTX 3050: exact Q4_0 repack vs Google's QAT GGUF, with and without the drafter",
    "",
    "Same serve.sh flags otherwise (context 32768, all layers on the card, Gemma 4 default sampling); drafter = the E4B QAT assistant, draft-mtp, 2 drafted tokens. 10 cases x 20 runs = 200 runs per cell.",
    "",
    "| Setting | Arm | Passed | Median s per case |",
    "| :--- | :--- | ---: | ---: |",
]
for s, d in SETTINGS:
    for a in ARMS:
        v = R[(a, s)]
        out.append(
            f"| {d} | {a} | {ok(v)}/{len(v)} | {statistics.median(r['wall_s'] for r in v):.2f} |"
        )
out += [
    "",
    "Failures by kind:",
    "",
    "| Setting | Arm | " + " | ".join(KINDS) + " |",
    "| :--- | :--- | " + " | ".join("---:" for _ in KINDS) + " |",
]
for s, d in SETTINGS:
    for a in ARMS:
        c = collections.Counter(kind(r) for r in R[(a, s)] if not r["pass"])
        out.append(f"| {d} | {a} | " + " | ".join(str(c[x]) for x in KINDS) + " |")
out += [
    "",
    "Fisher exact test, two-sided, on passed / failed runs (the 20 runs of a case share its question: read p as a guide).",
    "",
]
for s, d in SETTINGS:
    for x, y in [
        ("repack-none", "repack-q4x"),
        ("google-none", "google-q4x"),
        ("repack-none", "google-none"),
        ("repack-q4x", "google-q4x"),
    ]:
        a, b = R[(x, s)], R[(y, s)]
        out.append(
            f"- {d}: {x} {ok(a)}/{len(a)} vs {y} {ok(b)}/{len(b)}: p = {p(a, b):.3g}"
        )
with open(os.path.join(RES, "ARMS.md"), "w") as fh:
    fh.write("\n".join(out) + "\n")
print("\n".join(out))
