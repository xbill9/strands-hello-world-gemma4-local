# Strands Agents hello world on Gemma 4, served on a local GPU by llama.cpp

The ADK hello world agent from [adk-hello-world-gemma4-local](https://github.com/xbill9/adk-hello-world-gemma4-local), rebuilt on [Strands Agents](https://github.com/strands-agents/sdk-python) and run against the same Gemma 4 E2B on the same llama-server: a 4 GB GTX 1650 Ti, QAT Q4_0 weights with a QAT drafter for speculative decoding.

Same tools (`agents/hello_gemma/tools.py`, copied unchanged), same instruction, same two switches, and the same 10-case eval scored by the same code. Only the agent SDK differs: Strands reaches llama-server's OpenAI-compatible endpoint through its own `OpenAIModel`, ADK through LiteLLM.

## Run it

```
make install        # strands-agents[openai], system python3
make serve          # Gemma 4 E2B on :8080 (serve.sh, shared with the ADK rig; needs the gemma4-dev 1650 Ti rig's tpu.env)
make run            # chat in the terminal
make test           # offline tests of the tools
make eval-all       # 3 settings x 10 cases x 20 runs into results/
make report         # results/RESULTS.md, beside the ADK rig's results
```

Switches, read by `agents/hello_gemma/agent.py`:

- `GEMMA_RETRY_EMPTY=1` (default): when a model turn comes back with no text and no tool call, ask again, up to twice. Done in `RetryEmptyOpenAIModel.stream`.
- `GEMMA_DIFF_TOOL=1` (default): also offer `get_time_difference`, so the hours between two cities come from code.

## Results

Gemma 4 E2B, 200 runs per row (10 cases x 20), each run a new Strands `Agent`. The ADK rows are the ADK rig's published results on the same server and model.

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

The 10 Strands failures counted as "other": 7 are `two-cities` replies that give Chicago's 17:xx as "1:xx PM", a wrong 12-hour conversion (4 with no retry, 2 with the retry, 1 with the retry and the difference tool); 3 are `follow-up` runs with no retry whose first turn came back empty (the summary sorts a run by its last turn).

- 🟢 With the retry and the difference tool, both SDKs answer right 199 times in 200.
- ⚠️ With no retry, Strands came back empty after tool calls 12 times against ADK's 6, at p = 0.086 on the pass counts: a hint, not an established gap.
- ❌ The 12-hour conversion error appeared only in the Strands runs, in all three settings.

Scope: one GPU, one model (E2B), one server build, default sampling (Gemma 4's generation_config). E4B was not run on this rig. Versions are in `results/host.txt`; per-run records in `results/*.jsonl`.

## Install note

`strands-agents` 1.69.0 requires `watchdog<7`; this machine runs `watchdog` 7.1.1 and the agent and eval run with it. The ADK rig needs its `otel_compat.py` shim with `opentelemetry-api` 1.46, which the Strands install brings in.
