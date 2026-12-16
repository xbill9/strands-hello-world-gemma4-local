"""Generation and prompt speed, and drafter acceptance, summed over every request in llama-server logs.

python3 eval/server_speed.py logs/3050oem/server-*.log
"""

import re
import sys

T = re.compile(r"\|\s+(prompt eval|eval) time =\s+([\d.]+) ms /\s+(\d+) tokens")
A = re.compile(r"\(\s*(\d+) accepted /\s*(\d+) generated\)")

for path in sys.argv[1:]:
    ms = {"prompt eval": 0.0, "eval": 0.0}
    tok = {"prompt eval": 0, "eval": 0}
    acc = gen = n = 0
    with open(path) as fh:
        for line in fh:
            m = T.search(line)
            if m:
                ms[m[1]] += float(m[2])
                tok[m[1]] += int(m[3])
                n += m[1] == "eval"
            m = A.search(line)
            if m:
                acc += int(m[1])
                gen += int(m[2])
    out = (
        f"{path}: {n} requests, generated {tok['eval']} tokens at "
        f"{1000 * tok['eval'] / ms['eval']:.1f} tok/s, read {tok['prompt eval']} prompt tokens at "
        f"{1000 * tok['prompt eval'] / ms['prompt eval']:.0f} tok/s"
    )
    if gen:
        out += f", drafter accepted {acc} of {gen} ({acc / gen:.3f})"
    print(out)
