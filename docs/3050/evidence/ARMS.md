# E4B on the RTX 3050: exact Q4_0 repack vs Google's QAT GGUF, with and without the drafter

Same serve.sh flags otherwise (context 32768, all layers on the card, Gemma 4 default sampling); drafter = the E4B QAT assistant, draft-mtp, 2 drafted tokens. 10 cases x 20 runs = 200 runs per cell.

| Setting | Arm | Passed | Median s per case |
| :--- | :--- | ---: | ---: |
| hello world (2 tools) | repack-none | 142/200 | 1.02 |
| hello world (2 tools) | repack-q4x | 146/200 | 0.62 |
| hello world (2 tools) | google-none | 122/200 | 1.06 |
| hello world (2 tools) | google-q4x | 151/200 | 0.66 |
| + retry empty turns | repack-none | 184/200 | 1.11 |
| + retry empty turns | repack-q4x | 181/200 | 0.65 |
| + retry empty turns | google-none | 163/200 | 1.13 |
| + retry empty turns | google-q4x | 176/200 | 0.68 |
| + retry + get_time_difference | repack-none | 179/200 | 1.14 |
| + retry + get_time_difference | repack-q4x | 188/200 | 0.67 |
| + retry + get_time_difference | google-none | 181/200 | 1.19 |
| + retry + get_time_difference | google-q4x | 179/200 | 0.73 |

Failures by kind:

| Setting | Arm | empty reply after tool calls | no tool call | wrong hour difference | tool-call markup in the reply | wrong or extra tool calls | other |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | repack-none | 32 | 9 | 8 | 0 | 0 | 9 |
| hello world (2 tools) | repack-q4x | 34 | 10 | 4 | 0 | 0 | 6 |
| hello world (2 tools) | google-none | 42 | 13 | 13 | 0 | 0 | 10 |
| hello world (2 tools) | google-q4x | 24 | 11 | 7 | 0 | 0 | 7 |
| + retry empty turns | repack-none | 2 | 5 | 7 | 0 | 0 | 2 |
| + retry empty turns | repack-q4x | 3 | 7 | 8 | 0 | 0 | 1 |
| + retry empty turns | google-none | 8 | 10 | 15 | 0 | 0 | 4 |
| + retry empty turns | google-q4x | 3 | 7 | 10 | 0 | 0 | 4 |
| + retry + get_time_difference | repack-none | 7 | 9 | 0 | 0 | 0 | 5 |
| + retry + get_time_difference | repack-q4x | 3 | 5 | 0 | 0 | 1 | 3 |
| + retry + get_time_difference | google-none | 4 | 7 | 0 | 0 | 0 | 8 |
| + retry + get_time_difference | google-q4x | 8 | 11 | 0 | 0 | 0 | 2 |

Fisher exact test, two-sided, on passed / failed runs (the 20 runs of a case share its question: read p as a guide).

- hello world (2 tools): repack-none 142/200 vs repack-q4x 146/200: p = 0.738
- hello world (2 tools): google-none 122/200 vs google-q4x 151/200: p = 0.00256
- hello world (2 tools): repack-none 142/200 vs google-none 122/200: p = 0.0447
- hello world (2 tools): repack-q4x 146/200 vs google-q4x 151/200: p = 0.648
- + retry empty turns: repack-none 184/200 vs repack-q4x 181/200: p = 0.724
- + retry empty turns: google-none 163/200 vs google-q4x 176/200: p = 0.0945
- + retry empty turns: repack-none 184/200 vs google-none 163/200: p = 0.0029
- + retry empty turns: repack-q4x 181/200 vs google-q4x 176/200: p = 0.519
- + retry + get_time_difference: repack-none 179/200 vs repack-q4x 188/200: p = 0.145
- + retry + get_time_difference: google-none 181/200 vs google-q4x 179/200: p = 0.868
- + retry + get_time_difference: repack-none 179/200 vs google-none 181/200: p = 0.868
- + retry + get_time_difference: repack-q4x 188/200 vs google-q4x 179/200: p = 0.145
