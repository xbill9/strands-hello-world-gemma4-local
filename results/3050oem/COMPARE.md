# GTX 1650 Ti vs RTX 3050

Same serve.sh flags, llama.cpp build and GGUF files; 10 cases x 20 runs = 200 runs per cell.

| Setting | Model | 1650 Ti passed | 3050 passed | Fisher p | 1650 Ti median s | 3050 median s | 1650 Ti / 3050 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | E2B | 180/200 | 182/200 | 0.865 | 0.94 | 0.47 | 2.00x |
| + retry empty turns | E2B | 197/200 | 197/200 | 1 | 0.95 | 0.50 | 1.91x |
| + retry + get_time_difference | E2B | 199/200 | 195/200 | 0.215 | 0.90 | 0.50 | 1.81x |
| hello world (2 tools) | E4B | 161/200 | 146/200 | 0.0972 | 1.54 | 0.62 | 2.50x |
| + retry empty turns | E4B | 176/200 | 181/200 | 0.519 | 1.57 | 0.65 | 2.41x |
| + retry + get_time_difference | E4B | 185/200 | 188/200 | 0.691 | 1.47 | 0.67 | 2.18x |

Median seconds per case, by case (1650 Ti / 3050), + retry + get_time_difference:

| Model | city | alias | iana | weather | both | no-tool | unknown | follow-up | two-cities | difference |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| E2B | 0.83 / 0.47 | 0.81 / 0.44 | 0.96 / 0.50 | 0.76 / 0.42 | 1.47 / 0.73 | 0.97 / 0.61 | 0.47 / 0.28 | 1.86 / 0.96 | 1.39 / 0.65 | 0.77 / 0.40 |
| E4B | 1.41 / 0.62 | 1.39 / 0.62 | 1.55 / 0.63 | 1.28 / 0.59 | 2.39 / 0.96 | 1.33 / 0.78 | 1.30 / 0.58 | 3.16 / 1.30 | 2.56 / 0.89 | 1.37 / 0.57 |

Failures by kind on the RTX 3050:

| Setting | Model | empty reply after tool calls | no tool call | wrong hour difference | tool-call markup in the reply | wrong or extra tool calls | other |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | E2B | 14 | 0 | 2 | 0 | 0 | 2 |
| + retry empty turns | E2B | 1 | 0 | 2 | 0 | 0 | 0 |
| + retry + get_time_difference | E2B | 2 | 0 | 0 | 0 | 0 | 3 |
| hello world (2 tools) | E4B | 34 | 10 | 4 | 0 | 0 | 6 |
| + retry empty turns | E4B | 3 | 7 | 8 | 0 | 0 | 1 |
| + retry + get_time_difference | E4B | 3 | 5 | 0 | 0 | 1 | 3 |
