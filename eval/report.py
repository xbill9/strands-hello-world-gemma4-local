"""Write results/RESULTS.md: the Strands rig's E2B settings beside the same settings from the ADK rig.

python3 eval/report.py      (ADK results from $ADK_RESULTS, default ../adk-hello-world-gemma4-local/results)
"""

import collections
import json
import os

from scipy.stats import fisher_exact

from summary import KINDS, kind

HERE = os.path.dirname(os.path.abspath(__file__))
ADK = os.environ.get(
    "ADK_RESULTS",
    os.path.join(HERE, "..", "..", "adk-hello-world-gemma4-local", "results"),
)
SETTINGS = [
    ("e2b", "hello world (2 tools)"),
    ("e2b-retry", "+ retry empty turns"),
    ("e2b-retry-difftool", "+ retry + get_time_difference"),
]
RIGS = [("Strands", os.path.join(HERE, "..", "results")), ("ADK", ADK)]


def load(d, k):
    p = os.path.join(d, k + ".jsonl")
    return [json.loads(line) for line in open(p)] if os.path.exists(p) else []


R = {(rig, k): load(d, k) for rig, d in RIGS for k, _ in SETTINGS}
R = {key: v for key, v in R.items() if v}
cases = list(dict.fromkeys(r["case"] for v in R.values() for r in v))
ok = {key: sum(r["pass"] for r in v) for key, v in R.items()}
out = [
    "# Results",
    "",
    "Gemma 4 E2B on one llama-server, the same 10 cases scored by the same code. Each setting: 10 cases x 20 runs.",
    "Strands: one new Agent per case. ADK: one new session per case.",
    "",
    "| Setting | SDK | Passed | " + " | ".join(cases) + " | Median s per case |",
    "| :--- | :--- | ---: | " + " | ".join("---:" for _ in cases) + " | ---: |",
]
for k, d in SETTINGS:
    for rig, _ in RIGS:
        v = R.get((rig, k))
        if not v:
            continue
        per = [sum(r["pass"] for r in v if r["case"] == c) for c in cases]
        w = sorted(r["wall_s"] for r in v)
        out.append(
            f"| {d} | {rig} | {ok[(rig, k)]}/{len(v)} | "
            + " | ".join(map(str, per))
            + f" | {w[len(w) // 2]:.2f} |"
        )
out += [
    "",
    "Failures by kind:",
    "",
    "| Setting | SDK | " + " | ".join(KINDS) + " |",
    "| :--- | :--- | " + " | ".join("---:" for _ in KINDS) + " |",
]
for k, d in SETTINGS:
    for rig, _ in RIGS:
        if (rig, k) in R:
            c = collections.Counter(kind(r) for r in R[(rig, k)] if not r["pass"])
            out.append(
                f"| {d} | {rig} | " + " | ".join(str(c[x]) for x in KINDS) + " |"
            )
out += [
    "",
    "Fisher exact test, two-sided, on passed / failed runs, Strands against ADK at each setting. The 20 runs of a case share its question, so the runs are not fully independent: read the p values as a guide.",
    "",
]
for k, _ in SETTINGS:
    a, b = ("Strands", k), ("ADK", k)
    if a in R and b in R:
        na, nb = len(R[a]), len(R[b])
        p = fisher_exact([[ok[a], na - ok[a]], [ok[b], nb - ok[b]]])[1]
        out.append(f"- {k}: Strands {ok[a]}/{na} vs ADK {ok[b]}/{nb}: p = {p:.3g}")
open(os.path.join(HERE, "..", "results", "RESULTS.md"), "w").write(
    "\n".join(out) + "\n"
)
print("\n".join(out))
