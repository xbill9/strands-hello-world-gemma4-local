---
title: "The Same Strands Agent on Gemma 4, Twice as Fast on an 8 GB RTX 3050"
published: false
description: "The Strands Agents hello world on Gemma 4, moved from a 4 GB GTX 1650 Ti laptop to an 8 GB RTX 3050 desktop with the same llama.cpp build, flags and files: about twice as fast, the same pass rates over 1,200 runs. Plus Google's own E4B GGUF against the exact Q4_0 repack, with the drafter on and off."
tags: gemma, strands, llamacpp, llm
cover_image: https://raw.githubusercontent.com/xbill9/strands-hello-world-gemma4-local/main/docs/3050/devto-cover.b52ef304.jpg
---

The Strands Agents hello world on Gemma 4 answers questions about the time and weather in a city with three tools, against Gemma 4 served on a local GPU by llama.cpp. On a 4 GB GTX 1650 Ti laptop, E2B answered right 199 times in 200. The same agent, server flags, llama.cpp build and model files on an 8 GB RTX 3050 answer as often, in about half the time per question.

This article provides a step by step guide to moving the agent to a second GPU and measuring what changes: the same 10-case eval, scored by code, 200 runs per setting on each card. It then runs E4B from two weights files, the exact Q4_0 repack and Google's own QAT GGUF, each with and without the speculative-decoding drafter.

https://github.com/xbill9/strands-hello-world-gemma4-local

---

#### The Findings

**The RTX 3050 runs a question 1.8 to 2.5 times faster.** E2B takes 0.47 to 0.50 seconds per case at the median against 0.90 to 0.95 on the 1650 Ti. E4B takes 0.62 to 0.67 against 1.47 to 1.57. The larger model gains more.

**The answers are the same on both cards.** In all six settings the pass counts agree within chance. The largest gap is E4B with two tools, 161 of 200 on the laptop against 146 on the 3050 (Fisher p = 0.0972). With a retry for empty turns and a `get_time_difference` tool, E2B scores 199 and 195 of 200 and E4B 185 and 188.

**The drafter is worth about 1.7 times on E4B.** It doubles generation speed, from 60.0 to 123.3 tokens per second on the repack, and cuts the median time per case from 1.14 to 0.67 seconds. It accepted 76% of the tokens it drafted, on both files.

**Google's E4B GGUF without the drafter answers less often.** It passed 122 of 200 against the repack's 142 with two tools (p = 0.0447), and 163 against 184 with the retry (p = 0.0029). With the drafter on, the two files are level, and with both additions all four E4B setups score 179 to 188.

**What to do with it.**

- 🟢 Both cards give the same answers; the 3050 adds speed.
- 🟢 Keep the drafter on. It halves the wait and changes no pass count beyond chance on the repack.
- 🟢 Keep the retry and the time-difference tool on every card.
- ⚠️ Google's E4B GGUF holds both embedding tables at Q6_K. It is 896 MiB larger on disk and takes 204 MiB more on the card.

---

#### At This Point You Should Have…

- The agent and eval from [the first article](https://dev.to/aws-builders/a-strands-agents-hello-world-on-gemma-4-from-a-4-gb-laptop-gpu-31d5), or a clone of [strands-hello-world-gemma4-local](https://github.com/xbill9/strands-hello-world-gemma4-local)
- An NVIDIA GPU, here an RTX 3050 OEM with 8 GB, and a CUDA driver
- llama.cpp built with CUDA (`-DGGML_CUDA=ON`)
- `python3` with `strands-agents[openai]` 1.69.0 or later
- The Gemma 4 QAT Q4_0 GGUFs and their QAT drafters from Hugging Face

---

#### Step 1 — The Two Machines

The first card is a laptop's GTX 1650 Ti Max-Q with 4 GB, beside an i7-10750H:

```plaintext
$ cat docs/3050/evidence/host-1650ti-full.txt
python 3.14.7
strands-agents 1.69.0
openai 3.46.0
llama-server b909-7182ef7 /home/xbill/models/gemma-4-E2B-it-qat-q4_0-exact-v2/gemma-4-E2B-it-q4_0-exact.gguf
NVIDIA GeForce GTX 1650 Ti with Max-Q Design, 4096 MiB, 620.73.04
Model name:                              Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz
```

The second is a desktop's RTX 3050 OEM with 8 GB, beside an i7-5820K:

```plaintext
$ cat docs/3050/evidence/host-3050.txt
Python 3.14.11
openai 3.69.1
opentelemetry-api 1.46.1
opentelemetry-sdk 1.46.1
strands-agents 1.69.0
llama-server 7182ef71e same serve.sh as the 1650 Ti runs (CTX 32768, -ngl 99, draft-mtp n-max 1 for E2B, 2 for E4B)
NVIDIA GeForce RTX 3050 OEM, 8192 MiB, 615.78.08
host: gpu, Intel(R) Core(TM) i7-5820K CPU @ 3.30GHz
```

The llama.cpp commit, Strands Agents, and the model files match. The 3050 machine runs a newer `openai` client and Python patch release.

---

#### Step 2 — The Same Model Files

Both machines serve the same GGUFs, checked by SHA-256 against the 1650 Ti records:

```plaintext
$ cat docs/3050/evidence/model-sha256.txt
# SHA-256 on the RTX 3050 host against MODEL_SHA256 in the 1650 Ti rigs' tpu.env
2b want=419db9a6bf3bc15d770c85ccf9216827aa88c64fe8f3d72fbe5674f48efe2dc8 got=419db9a6bf3bc15d770c85ccf9216827aa88c64fe8f3d72fbe5674f48efe2dc8
4b want=5462cc102b7d22c4748f9b8e82091f2ae064e10a45525151af6f9a7d0da7caf9 got=5462cc102b7d22c4748f9b8e82091f2ae064e10a45525151af6f9a7d0da7caf9
google got=676c35070db6dbe52f93e9c864ee0fba4eddea94b9c875d9cb10daff453fbaee
```

The last line is Google's E4B file from Step 8. The files are on Hugging Face: [xbill9/gemma-4-E2B-it-qat-q4_0-exact-gguf](https://huggingface.co/xbill9/gemma-4-E2B-it-qat-q4_0-exact-gguf) and [xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf](https://huggingface.co/xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf), with their drafters beside them.

---

#### Step 3 — The Same Server Flags, Two New Switches

`serve.sh` is unchanged for the card: every layer on the GPU, a 32,768-token context, thinking off, Gemma 4's sampling settings as server defaults, and the QAT drafter. It takes two switches for the E4B runs later on:

```bash
GGUF=${GGUF:-$(get MODEL_PATH)}
SPEC=()
[ "${DRAFT:-1}" = 1 ] && SPEC=(-md "$(get SPEC_DRAFT_MODEL)" --spec-type draft-mtp -ngld all --spec-draft-n-max "$(get SPEC_DRAFT_N_MAX)")
exec "$(get LLAMA_SERVER_BIN)" -m "$GGUF" --alias "gemma-4-$M" \
  --host 127.0.0.1 --port 8080 -ngl 99 -c "$CTX" -fa 1 -t 6 -tb 12 --parallel 1 \
  --jinja --reasoning off --metrics --temp 1.0 --top-k 64 --top-p 0.95 "${SPEC[@]}"
```

`GGUF=/path/file.gguf` serves another weights file under the same alias, and `DRAFT=0` drops the drafter. With neither set, the command line is the one the 1650 Ti ran.

```bash
make serve M=e2b                                   # E2B with its drafter
GGUF=~/models/gemma-4-E4B_q4_0-it.gguf DRAFT=0 make serve M=e4b
```

---

#### Step 4 — The Agent on the 3050

`make run` opens the terminal chat. The same three questions as on the laptop, with the E2B server up on the 3050:

```plaintext
$ date; make run   (RTX 3050, serve.sh e2b)
Wed Dec 16 09:50:35 AM EST 2026
weather_time_agent on gemma-4-e2b - empty line or Ctrl-D quits

[user]: [weather_time_agent]: 
Tool #1: get_current_time
The current time in Tokyo is 2026-12-16 23:50:36 JST+0900.

[user]: [weather_time_agent]: 
Tool #2: get_time_difference
Tokyo is 17 hours ahead of Los Angeles.

[user]: [weather_time_agent]: 
Tool #3: get_weather
I am unable to provide the weather for Paris today because I do not have a live weather data provider configured.
```

The machine's clock read 09:50 EST, so 23:50 in Tokyo is right, and so are the other two answers.

---

#### Step 5 — The Same Eval, 1,200 Runs

The eval runs ten questions, each in a new Strands `Agent`, 20 times per setting, and scores each run by code from the agent's own conversation: the tool calls and their cities, a non-empty reply, every clock time the tool returned, no invented weather, and the right hour difference. Three settings per model: two tools, then a retry for empty turns, then the retry plus `get_time_difference`.

```bash
make eval-all M=e2b && make eval-all M=e4b   # 6 settings x 200 runs
make compare                                 # results/3050oem/COMPARE.md
```

`eval/compare.py` puts the 1650 Ti results and the 3050 results side by side, with a Fisher exact test on each pair of pass counts.

---

#### Step 6 — Pass Counts on Both Cards

| Setting | Model | 1650 Ti | 3050 | Fisher p |
| :--- | :--- | ---: | ---: | ---: |
| two tools | E2B | 180/200 | 182/200 | 0.865 |
| + retry empty turns | E2B | 197/200 | 197/200 | 1 |
| + retry + `get_time_difference` | E2B | 199/200 | 195/200 | 0.215 |
| two tools | E4B | 161/200 | 146/200 | 0.0972 |
| + retry empty turns | E4B | 176/200 | 181/200 | 0.519 |
| + retry + `get_time_difference` | E4B | 185/200 | 188/200 | 0.691 |

Every pair is within chance. The failure kinds repeat too. The commonest is an empty reply after correct tool calls: E4B with two tools did it 34 times on the 3050 and 31 on the 1650 Ti, and the retry brings it to 3 and 2. The time-difference tool takes E4B's wrong hour differences from 8 to 0 on both cards.

---

#### Step 7 — Time per Question on Both Cards

Median seconds for a whole case, every turn and tool call included:

| Setting | Model | 1650 Ti | 3050 | 1650 Ti / 3050 |
| :--- | :--- | ---: | ---: | ---: |
| two tools | E2B | 0.94 | 0.47 | 2.00x |
| + retry empty turns | E2B | 0.95 | 0.50 | 1.91x |
| + retry + `get_time_difference` | E2B | 0.90 | 0.50 | 1.81x |
| two tools | E4B | 1.54 | 0.62 | 2.50x |
| + retry empty turns | E4B | 1.57 | 0.65 | 2.41x |
| + retry + `get_time_difference` | E4B | 1.47 | 0.67 | 2.18x |

The longest case is the follow-up, two user turns with a tool call each. E4B takes 3.16 seconds for it on the 1650 Ti and 1.30 on the 3050.

Card memory with the E2B server up is about the same on both: 1,761 MiB on the 1650 Ti and 1,783 MiB on the 3050.

---

#### Step 8 — Google's E4B GGUF

Google publishes its own QAT Q4_0 GGUF for E4B. The 1650 Ti runs of a separate GSM8K test used revision `4b4a2c1`, so the same revision here:

```bash
hf download google/gemma-4-E4B-it-qat-q4_0-gguf gemma-4-E4B_q4_0-it.gguf --revision 4b4a2c1 \
  --local-dir ~/models/gemma-4-E4B-it-qat-q4_0-google
```

Its SHA-256 matches the one recorded on the laptop, `676c35070db6dbe52f93e9c864ee0fba4eddea94b9c875d9cb10daff453fbaee`. The two files hold the same 666 tensors at different types, read with the `gguf` Python package:

```plaintext
repack: 666 tensors
  Q4_0: 345 tensors, 4003 MiB
  F32: 321 tensors, 2 MiB
google: 666 tensors
  Q6_K: 2 tensors, 2730 MiB
  Q4_0: 342 tensors, 2116 MiB
  F16: 1 tensors, 52 MiB
  F32: 321 tensors, 2 MiB
  largest: per_layer_token_embd.weight Q6_K 2205 MiB
  largest: token_embd.weight Q6_K 525 MiB
```

The exact repack stores every weight matrix at Q4_0, embeddings included. Google's file keeps the token embeddings and the per-layer embeddings at Q6_K and one projection at F16. On disk that is 5,154,941,280 bytes against 4,215,695,712.

---

#### Step 9 — Four E4B Setups

Two files, each with and without the drafter (2 drafted tokens), three settings each, 200 runs per cell, all on the 3050. The repack with the drafter is the E4B run from Step 6.

| Setting | Repack, no drafter | Repack + drafter | Google, no drafter | Google + drafter |
| :--- | ---: | ---: | ---: | ---: |
| two tools | 142/200 | 146/200 | 122/200 | 151/200 |
| + retry empty turns | 184/200 | 181/200 | 163/200 | 176/200 |
| + retry + `get_time_difference` | 179/200 | 188/200 | 181/200 | 179/200 |

`make arms` writes the table and twelve Fisher tests into `results/3050oem/ARMS.md`. Each server's log names the file it loaded, and only the two drafter setups log drafted tokens.

With both additions the four setups are level: 179 to 188, lowest p = 0.145. Google's file without the drafter is the one that trails, in the first two settings.

---

#### Step 10 — What the Drafter Buys

llama-server logs the timing of every request. `eval/server_speed.py` sums them over each server's whole run:

```plaintext
$ python3 eval/server_speed.py logs/3050oem/server-*.log
server-e2b.log: 1322 requests, generated 46249 tokens at 162.2 tok/s, read 70226 prompt tokens at 1183 tok/s, drafter accepted 20937 of 24468 (0.856)
server-e4b-google-none.log: 1381 requests, generated 41021 tokens at 55.9 tok/s, read 69566 prompt tokens at 630 tok/s
server-e4b-google-q4x.log: 1375 requests, generated 40521 tokens at 114.3 tok/s, read 69413 prompt tokens at 617 tok/s, drafter accepted 23712 of 31274 (0.758)
server-e4b.log: 1335 requests, generated 40061 tokens at 123.3 tok/s, read 69611 prompt tokens at 641 tok/s, drafter accepted 23507 of 30888 (0.761)
server-e4b-repack-none.log: 1375 requests, generated 43263 tokens at 60.0 tok/s, read 69954 prompt tokens at 655 tok/s
```

The drafter takes E4B generation from 60.0 to 123.3 tokens per second on the repack (2.06x) and from 55.9 to 114.3 on Google's file (2.04x). It accepted 76% of drafted tokens on each file, and 86% for E2B, which drafts one token at a time. Per case, where reading the prompt and running the tools also count, the median falls by 1.61 to 1.72 times:

```plaintext
repack-retry-difftool: 1.14 / 0.67 = 1.70x
google-retry-difftool: 1.19 / 0.73 = 1.64x
```

The drafter costs 98 MiB of card memory: 3,413 MiB for the repack with it, 3,315 MiB without.

---

#### Step 11 — Where Google's File Falls Behind

Without the drafter, Google's file fails more often in the same two ways the agent fails everywhere, empty replies after tool calls and wrong hour differences:

| E4B, no drafter | Empty reply after tool calls | Wrong hour difference | No tool call |
| :--- | ---: | ---: | ---: |
| repack, two tools | 32 | 8 | 9 |
| Google, two tools | 42 | 13 | 13 |
| repack, + retry | 2 | 7 | 5 |
| Google, + retry | 8 | 15 | 10 |

On the hour-difference question with the retry, Google's file without the drafter passed 5 of 20. With `get_time_difference` offered it passed 19 of 20, and stated 17 hours every time it stated one.

The 3050 holds both files with room to spare: 3,617 MiB for Google's with the drafter, 3,413 MiB for the repack with it.

---

#### 🔎 Tip: Swap One Thing per Run

```bash
make serve M=e4b                                          # repack + drafter
DRAFT=0 make serve M=e4b                                  # repack, no drafter
GGUF=$GOOG DRAFT=0 make serve M=e4b                       # Google, no drafter
GGUF=$GOOG make serve M=e4b                               # Google + drafter
```

Each switch changes one argument of one command and leaves the alias as `gemma-4-e4b`, so the agent and the eval run unchanged against all four. Copy the server log beside the results after each run: the log records the file loaded and the drafter's statistics, which is how a run is checked after the fact.

---

#### Compare and Contrast

The full setup, the retry plus `get_time_difference`, on each card:

| Card | Model | Passed | Median s per case |
| :--- | :--- | ---: | ---: |
| 🥇 RTX 3050 | E2B | 195/200 | 0.50 |
| 🥈 GTX 1650 Ti | E2B | 199/200 | 0.90 |
| 🥉 RTX 3050 | E4B | 188/200 | 0.67 |
| GTX 1650 Ti | E4B | 185/200 | 1.47 |

E4B on the 3050, full setup:

| Weights | Drafter | Passed | Median s per case |
| :--- | :--- | ---: | ---: |
| 🥇 Repack | on | 188/200 | 0.67 |
| 🥈 Google | on | 179/200 | 0.73 |
| 🥉 Google | off | 181/200 | 1.19 |
| Repack | off | 179/200 | 1.14 |

- **RTX 3050.** 🟢 1.8 to 2.5 times faster per case. 🟢 Same pass rates as the laptop. 🟢 Holds every E4B setup in 3,617 MiB or less.
- **GTX 1650 Ti.** 🟢 Same answers in 4 GB. ⚠️ About half the speed.
- **The drafter.** 🟢 About 1.7 times faster per case on E4B, 76% of drafted tokens accepted. 🟢 98 MiB of card memory.
- **Google's E4B GGUF.** ⚠️ 122 and 163 of 200 without the drafter, against 142 and 184 for the repack. 🟢 Level with the repack once the drafter is on. ⚠️ 204 MiB more card memory.

---

#### So, Which One?

For this agent, the card decides the speed and nothing else. The 3050 answers in about half the time with the same pass counts, so a bigger card is worth buying for speed, and a 4 GB card is enough for the answers.

On either card, serve E2B with its drafter, the retry and the time-difference tool. For E4B, the exact Q4_0 repack with the drafter scored highest of the four setups and is the smallest file.

---

#### Summary

The goal of this article was to move a Strands Agents agent on Gemma 4 from a 4 GB laptop GPU to an 8 GB desktop GPU and measure what changes. The key to the solution was holding everything else fixed (llama.cpp build, server flags, model files by SHA-256, the agent and its eval) and scoring every run by code. The results were:

- 🟢 The RTX 3050 runs a case 1.8 to 2.5 times faster than the GTX 1650 Ti.
- 🟢 Pass counts match on every setting; the lowest Fisher p is 0.0972.
- 🟢 With the retry and `get_time_difference`, E2B scores 195 of 200 on the 3050 and E4B 188.
- 🟢 The drafter doubles E4B's generation speed and accepts 76% of drafted tokens.
- ⚠️ Google's E4B GGUF without the drafter passed 122 and 163 of 200 against the repack's 142 and 184.
- 🟢 With both additions, all four E4B setups score 179 to 188 of 200.

Scope: one GTX 1650 Ti Max-Q with 4 GB (driver 620.73.04, i7-10750H) and one RTX 3050 OEM with 8 GB (driver 615.78.08, i7-5820K), llama.cpp `7182ef7` on both, Strands Agents 1.69.0. The 3050 runs ran on 2026-12-15. The client libraries differ: `openai` 3.46.0 and Python 3.14.7 on the laptop, 3.69.1 and 3.14.11 on the desktop. Gemma 4 E2B and E4B QAT Q4_0, one request at a time, thinking off, Gemma 4's sampling settings; the Google-file and no-drafter setups ran on the 3050 only. Ten cases, 20 sampled runs each per setting; the 20 runs of a case share its question, so the 200 are not fully independent and the Fisher tests are a guide.

The strategy for running a Strands Agents agent on Gemma 4 across two local GPUs was validated with an incremental step by step approach.

---

#### References

- [strands-hello-world-gemma4-local on GitHub](https://github.com/xbill9/strands-hello-world-gemma4-local)
- [1650 Ti vs RTX 3050: results/3050oem/COMPARE.md](https://github.com/xbill9/strands-hello-world-gemma4-local/blob/main/results/3050oem/COMPARE.md)
- [The four E4B setups: results/3050oem/ARMS.md](https://github.com/xbill9/strands-hello-world-gemma4-local/blob/main/results/3050oem/ARMS.md)
- [The first article: a Strands Agents hello world on Gemma 4 from a 4 GB laptop GPU](https://dev.to/aws-builders/a-strands-agents-hello-world-on-gemma-4-from-a-4-gb-laptop-gpu-31d5)
- [Strands Agents SDK for Python](https://github.com/strands-agents/sdk-python)
- [Exact Q4_0 Gemma 4 E4B GGUF on Hugging Face](https://huggingface.co/xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf)
- [Google's Gemma 4 E4B QAT Q4_0 GGUF on Hugging Face](https://huggingface.co/google/gemma-4-E4B-it-qat-q4_0-gguf)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)

Hope you enjoyed it!
