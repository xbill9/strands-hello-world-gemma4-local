# Results

Each setting: 10 cases x 20 runs = 200 runs, each a new Strands Agent, scored by code (eval/run_eval.py).

| Setting | Model | Passed | city | alias | iana | weather | both | no-tool | unknown | follow-up | two-cities | difference | Median s per case |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | E2B | 180/200 | 16 | 19 | 18 | 20 | 20 | 20 | 20 | 17 | 14 | 16 | 0.94 |
| + retry empty turns | E2B | 197/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 18 | 19 | 0.95 |
| + retry + get_time_difference | E2B | 199/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 20 | 0.91 |
| hello world (2 tools) | E4B | 161/200 | 10 | 14 | 13 | 19 | 19 | 20 | 17 | 12 | 17 | 20 | 1.54 |
| + retry empty turns | E4B | 176/200 | 19 | 20 | 19 | 12 | 19 | 20 | 20 | 17 | 18 | 12 | 1.57 |
| + retry + get_time_difference | E4B | 185/200 | 19 | 17 | 19 | 14 | 17 | 20 | 20 | 19 | 20 | 20 | 1.47 |

Failures by kind:

| Setting | Model | empty reply after tool calls | no tool call | wrong hour difference | tool-call markup in the reply | wrong or extra tool calls | other |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | E2B | 12 | 0 | 1 | 0 | 0 | 7 |
| + retry empty turns | E2B | 0 | 0 | 1 | 0 | 0 | 2 |
| + retry + get_time_difference | E2B | 0 | 0 | 0 | 0 | 0 | 1 |
| hello world (2 tools) | E4B | 31 | 1 | 0 | 0 | 0 | 7 |
| + retry empty turns | E4B | 2 | 9 | 8 | 0 | 0 | 5 |
| + retry + get_time_difference | E4B | 4 | 9 | 0 | 0 | 0 | 2 |

Fisher exact test, two-sided, on passed / failed runs. The 20 runs of a case share its question, so the 200 runs are not fully independent: read the p values as a guide.

- e2b 180/200 vs e4b 161/200: p = 0.0107
- e2b-retry 197/200 vs e4b-retry 176/200: p = 2.79e-05
- e2b-retry-difftool 199/200 vs e4b-retry-difftool 185/200: p = 0.000409
- e2b-retry 197/200 vs e2b 180/200: p = 0.000339
- e4b-retry 176/200 vs e4b 161/200: p = 0.054
- e2b-retry-difftool 199/200 vs e2b-retry 197/200: p = 0.623
- e4b-retry-difftool 185/200 vs e4b-retry 176/200: p = 0.177
