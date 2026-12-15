# Strands Agents hello world on Gemma 4, served on a local GPU by llama.cpp

A weather-and-time hello world agent on [Strands Agents](https://github.com/strands-agents/sdk-python) 1.69.0, against Gemma 4 E2B and E4B on a local llama-server: a 4 GB GTX 1650 Ti, and the same runs on an 8 GB RTX 3050, QAT Q4_0 weights with a QAT drafter for speculative decoding. Strands reaches llama-server's OpenAI-compatible endpoint through its `OpenAIModel`. A 10-case eval scores the agent by code.

## Run it

```
make install          # strands-agents[openai], system python3
make serve [M=e4b]    # Gemma 4 E2B (default) or E4B on :8080 (needs the gemma4-dev 1650 Ti rigs' tpu.env)
make run [M=e4b]      # chat in the terminal
make test             # offline tests of the tools
make eval-all [M=e4b] # 3 settings x 10 cases x 20 runs into results/
make summary          # pass counts and failure kinds per results file
make report           # results/RESULTS.md
make compare          # results/3050oem/COMPARE.md: 1650 Ti vs RTX 3050
make arms             # results/3050oem/ARMS.md: E4B repack vs Google GGUF, drafter on/off
```

The agent has three tools: `get_current_time`, `get_weather` (which reports that no weather provider is configured) and `get_time_difference`. Switches, read by `agents/hello_gemma/agent.py`:

- `GEMMA_RETRY_EMPTY=1` (default): when a model turn comes back with no text and no tool call, ask again, up to twice. Done in `RetryEmptyOpenAIModel.stream`.
- `GEMMA_DIFF_TOOL=1` (default): offer `get_time_difference`, so the hours between two cities come from code; 0 leaves the time and weather tools.

`serve.sh` takes two more: `GGUF=/path/file.gguf` serves another weights file in place of the rig's, and `DRAFT=0` drops the drafter.

Neither switch touches sampling: the agent sends no sampling parameters, so the server's defaults apply (Gemma 4's generation_config: temperature 1.0, top-k 64, top-p 0.95, set in `serve.sh`).

## The eval

Ten cases, each one new `Agent` given one or more user turns: a city, an alias (NYC), an IANA zone, weather, time and weather together, a greeting that needs no tool, an unknown city, a follow-up turn, two cities, and an hour difference. `eval/run_eval.py` reads the tool calls and tool results from the agent's conversation and checks the calls, that the reply is not empty, that it repeats every time the tool returned, that it invents no weather, and that it states the right hour difference.

## Results

GTX 1650 Ti (4 GB, laptop):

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

- 🟢 With the retry and the difference tool, E2B answers right 199 times in 200.
- 🟢 The retry removes most empty replies after tool calls: E2B goes from 12 to 0 and E4B from 31 to 2.
- ⚠️ E4B called `get_weather` in 45 of the 60 weather runs across its three settings; the other 15 answered without the tool.
- ❌ The remaining time failures are misreadings of the tool's answer, for example Chicago's 17:xx given as "1:xx PM" (7 E2B runs). The "other" column also holds 13 `follow-up` runs whose first turn came back empty; the summary sorts a run by its last turn.

## GTX 1650 Ti vs RTX 3050

The same six settings on an 8 GB RTX 3050 OEM (desktop, i7-5820K): the same `serve.sh` flags, llama.cpp build and GGUF files (SHA-256 checked), 200 runs per setting. Median seconds per case is the time for one whole case, every turn and tool call included.

| Setting | Model | 1650 Ti passed | 3050 passed | Fisher p | 1650 Ti median s | 3050 median s | 1650 Ti / 3050 |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | E2B | 180/200 | 182/200 | 0.865 | 0.94 | 0.47 | 2.00x |
| + retry empty turns | E2B | 197/200 | 197/200 | 1 | 0.95 | 0.50 | 1.91x |
| + retry + get_time_difference | E2B | 199/200 | 195/200 | 0.215 | 0.90 | 0.50 | 1.81x |
| hello world (2 tools) | E4B | 161/200 | 146/200 | 0.0972 | 1.54 | 0.62 | 2.50x |
| + retry empty turns | E4B | 176/200 | 181/200 | 0.519 | 1.57 | 0.65 | 2.41x |
| + retry + get_time_difference | E4B | 185/200 | 188/200 | 0.691 | 1.47 | 0.67 | 2.18x |

Failures by kind on the RTX 3050:

| Setting | Model | empty reply after tool calls | no tool call | wrong hour difference | tool-call markup in the reply | wrong or extra tool calls | other |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| hello world (2 tools) | E2B | 14 | 0 | 2 | 0 | 0 | 2 |
| + retry empty turns | E2B | 1 | 0 | 2 | 0 | 0 | 0 |
| + retry + get_time_difference | E2B | 2 | 0 | 0 | 0 | 0 | 3 |
| hello world (2 tools) | E4B | 34 | 10 | 4 | 0 | 0 | 6 |
| + retry empty turns | E4B | 3 | 7 | 8 | 0 | 0 | 1 |
| + retry + get_time_difference | E4B | 3 | 5 | 0 | 0 | 1 | 3 |

- 🟢 The 3050 runs a case 1.8 to 2.0 times faster with E2B and 2.2 to 2.5 times faster with E4B. The longest case, E4B's follow-up, goes from 3.16 s to 1.30 s.
- 🟢 Pass counts match within chance on every setting: the lowest Fisher p is 0.097.
- 🟢 The fixes hold on the second card: the retry takes E4B's empty replies after tool calls from 34 to 3, and `get_time_difference` takes its wrong hour differences from 8 to 0.
- ⚠️ The client differs: openai 3.69.1 on the 3050 host, 3.46.0 on the 1650 Ti host.

## E4B on the RTX 3050: exact repack vs Google's GGUF, drafter on and off

Two E4B weights files, each with and without the drafter: the exact Q4_0 repack (`xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf`, the file in every run above) and Google's own `google/gemma-4-E4B-it-qat-q4_0-gguf` at `4b4a2c1`; drafter = the E4B QAT assistant, 2 drafted tokens. `repack-q4x` is the E4B run in the table above. 200 runs per cell.

| Setting | repack, no drafter | repack + drafter | Google, no drafter | Google + drafter |
| :--- | ---: | ---: | ---: | ---: |
| hello world (2 tools) | 142/200, 1.02 s | 146/200, 0.62 s | 122/200, 1.06 s | 151/200, 0.66 s |
| + retry empty turns | 184/200, 1.11 s | 181/200, 0.65 s | 163/200, 1.13 s | 176/200, 0.68 s |
| + retry + get_time_difference | 179/200, 1.14 s | 188/200, 0.67 s | 181/200, 1.19 s | 179/200, 0.73 s |

Times are median seconds per case.

- 🟢 The drafter makes a case 1.6 to 1.7 times faster on both files. It accepted 76% of drafted tokens on each (23,507 of 30,888 on the repack, 23,712 of 31,274 on Google's).
- 🟢 With the retry and `get_time_difference`, all four arms land between 179 and 188 of 200; no pair differs (lowest p = 0.145).
- ⚠️ Google's file with no drafter passed less often than the repack with no drafter: 122 vs 142 (p = 0.045) and, with the retry, 163 vs 184 (p = 0.0029). Its extra failures are mostly empty replies after tool calls and wrong hour differences. With the drafter on, Google's file is level with the repack (151 vs 146, 176 vs 181).

Failure kinds and every Fisher test are in `results/3050oem/ARMS.md`.

Per-case timings are in `results/3050oem/COMPARE.md`; versions in `results/3050oem/host.txt`; per-run records in `results/3050oem/*.jsonl`.

Scope: two GPUs (4 GB GTX 1650 Ti, 8 GB RTX 3050), one llama-server build (7182ef7), two models, two E4B weights files on the 3050 only, default sampling, 200 runs per setting per GPU. Versions are in `results/host.txt` and `results/3050oem/host.txt`; per-run records in `results/*.jsonl` and `results/3050oem/*.jsonl`.

## Install note

`strands-agents` 1.69.0 requires `watchdog<7`; both machines run `watchdog` 7.1.1 and the agent and eval run with it.
