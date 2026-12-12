# Results

Gemma 4 E2B on one llama-server, the same 10 cases scored by the same code. Each setting: 10 cases x 20 runs.
Strands: one new Agent per case. ADK: one new session per case.

| Setting | SDK | Passed | city | alias | iana | weather | both | no-tool | unknown | follow-up | two-cities | difference | Median s per case |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | Strands | 180/200 | 16 | 19 | 18 | 20 | 20 | 20 | 20 | 17 | 14 | 16 | 0.94 |
| hello world (2 tools) | ADK | 190/200 | 19 | 20 | 20 | 19 | 20 | 20 | 20 | 19 | 16 | 17 | 0.95 |
| + retry empty turns | Strands | 197/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 18 | 19 | 0.95 |
| + retry empty turns | ADK | 199/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 0.95 |
| + retry + get_time_difference | Strands | 199/200 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 20 | 19 | 20 | 0.91 |
| + retry + get_time_difference | ADK | 199/200 | 20 | 20 | 20 | 19 | 20 | 20 | 20 | 20 | 20 | 20 | 0.91 |

Failures by kind:

| Setting | SDK | empty reply after tool calls | no tool call | wrong hour difference | tool-call markup in the reply | wrong or extra tool calls | other |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | Strands | 12 | 0 | 1 | 0 | 0 | 7 |
| hello world (2 tools) | ADK | 6 | 1 | 3 | 0 | 0 | 0 |
| + retry empty turns | Strands | 0 | 0 | 1 | 0 | 0 | 2 |
| + retry empty turns | ADK | 0 | 0 | 1 | 0 | 0 | 0 |
| + retry + get_time_difference | Strands | 0 | 0 | 0 | 0 | 0 | 1 |
| + retry + get_time_difference | ADK | 0 | 0 | 0 | 0 | 1 | 0 |

Fisher exact test, two-sided, on passed / failed runs, Strands against ADK at each setting. The 20 runs of a case share its question, so the runs are not fully independent: read the p values as a guide.

- e2b: Strands 180/200 vs ADK 190/200: p = 0.0861
- e2b-retry: Strands 197/200 vs ADK 199/200: p = 0.623
- e2b-retry-difftool: Strands 199/200 vs ADK 199/200: p = 1
