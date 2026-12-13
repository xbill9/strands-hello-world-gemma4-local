---
title: "A Strands Agents Hello World on Gemma 4, From a 4 GB Laptop GPU"
published: false
description: "A weather-and-time agent on Strands Agents 1.69.0, against Gemma 4 E2B and E4B served by llama.cpp on a 4 GB GTX 1650 Ti, scored by code over 200 runs per setting. E2B answers right 199 times in 200 with a retry for empty turns and a tool for time differences."
tags: gemma, strands, llamacpp, llm
cover_image: https://raw.githubusercontent.com/xbill9/strands-hello-world-gemma4-local/main/docs/devto-cover.914948c1.jpg
---

A Strands Agents hello world runs right 199 times in 200 on Gemma 4 E2B from a 4 GB laptop GPU, in 0.91 seconds per question at the median. It gets there with two small additions: a retry when the model returns an empty turn, and a tool that computes the hours between two cities. The larger E4B scores 185 of 200 with the same additions.

The agent answers questions about the time and weather in a city with three tools: `get_current_time`, `get_weather` and `get_time_difference`. The weather tool has no data provider behind it and says so. llama.cpp serves Gemma 4 on the laptop's GPU with an OpenAI-compatible API, and Strands reaches it through its own `OpenAIModel`. No cloud account and no API key.

This article provides a step by step guide to running a Strands Agents agent against a local 4 GB GPU, served by llama.cpp with Gemma 4 E2B and E4B. A 10-case eval, scored by code from the agent's own conversation, runs every setting 200 times.

https://github.com/xbill9/strands-hello-world-gemma4-local

---

#### The Findings

**E2B answers right 199 times in 200** with a retry for empty turns and a `get_time_difference` tool. E4B reaches 185 of 200 with the same two additions, and E2B scores higher in every setting.

**The commonest failure is an empty reply after correct tool calls.** The model calls the right tool, reads the result, and ends its turn with no text. E2B did it in 12 of 200 runs and E4B in 31. Asking again, up to twice, brought E2B to 0 and E4B to 2 and 4.

**Arithmetic belongs in a tool.** Asked how many hours Tokyo is ahead of Los Angeles, E4B with the retry and two tools stated 17 in 12 of 20 runs and 16 or 15 in the other 8. With `get_time_difference` offered, both models stated 17 every time.

**E4B sometimes answers weather questions without calling the weather tool.** Across its three settings it called `get_weather` in 45 of 60 weather runs. The other 15 replies say there is no live weather data, which is true, and the eval counts them as fails because the case requires the call.

**What to do with it.**

- 🟢 Serve E2B. It scores higher and answers in 0.91 s against 1.47 s.
- 🟢 Retry a turn that comes back with no text and no tool call. It is one small subclass of Strands' `OpenAIModel`.
- 🟢 Put any arithmetic the agent needs into a tool.
- ⚠️ Check clock times in replies: E2B gave Chicago's 17:xx as "1:xx PM" in 7 of its 600 runs.

---

#### At This Point You Should Have…

- An NVIDIA GPU with 4 GB, here a GTX 1650 Ti Max-Q, and a CUDA driver
- llama.cpp built with CUDA (`-DGGML_CUDA=ON`)
- `python3` with `strands-agents[openai]` 1.69.0 or later
- The Gemma 4 QAT Q4_0 GGUFs and their QAT drafters from Hugging Face (Step 2)
- A clone of [strands-hello-world-gemma4-local](https://github.com/xbill9/strands-hello-world-gemma4-local)

---

#### Step 1 — The Machine

A laptop with a GTX 1650 Ti Max-Q and an i7-10750H. Every version recorded at run time:

```plaintext
$ cat docs/evidence/host.txt
python 3.14.7
strands-agents 1.69.0
openai 3.46.0
llama-server b909-7182ef7 /home/xbill/models/gemma-4-E2B-it-qat-q4_0-exact-v2/gemma-4-E2B-it-q4_0-exact.gguf
NVIDIA GeForce GTX 1650 Ti with Max-Q Design, 4096 MiB, 620.73.04
Model name:                              Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz
version: 0.7.0-dev (build 909, commit 7182ef7)
```

---

#### Step 2 — The Model Files

Gemma 4's QAT Q4_0 checkpoints and their QAT drafters, converted to GGUF, are on Hugging Face:

- [xbill9/gemma-4-E2B-it-qat-q4_0-exact-gguf](https://huggingface.co/xbill9/gemma-4-E2B-it-qat-q4_0-exact-gguf) and its drafter [xbill9/gemma-4-E2B-it-qat-assistant-q4_0-exact-gguf](https://huggingface.co/xbill9/gemma-4-E2B-it-qat-assistant-q4_0-exact-gguf)
- [xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf](https://huggingface.co/xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf) and its drafter [xbill9/gemma-4-E4B-it-qat-assistant-q4_0-exact-gguf](https://huggingface.co/xbill9/gemma-4-E4B-it-qat-assistant-q4_0-exact-gguf)

```bash
hf download xbill9/gemma-4-E2B-it-qat-q4_0-exact-gguf --local-dir ~/models/gemma-4-E2B-it-qat-q4_0-exact-gguf
```

---

#### Step 3 — Serving With llama.cpp

`serve.sh` starts `llama-server` on port 8080 with a model alias the agent can name, Gemma 4's sampling settings as server defaults (temperature 1.0, top-k 64, top-p 0.95), thinking off, and the drafter for speculative decoding:

```bash
llama-server -m gemma-4-E2B-it-q4_0-exact.gguf --alias gemma-4-e2b \
  --host 127.0.0.1 --port 8080 -ngl 99 -c 32768 -fa 1 --parallel 1 \
  --jinja --reasoning off --temp 1.0 --top-k 64 --top-p 0.95 \
  -md gemma-4-E2B-it-qat-assistant-q4_0-exact.gguf --spec-type draft-mtp -ngld all --spec-draft-n-max 1
```

`make serve` starts E2B and waits for `/health`; `make serve M=e4b` starts E4B. With the E2B server up:

```plaintext
card memory with the E2B server up (serve.sh e2b): 1761 MiB
```

---

#### Step 4 — Pointing Strands at the Server

Strands' `OpenAIModel` takes the OpenAI client's arguments, so a `base_url` sends it to any OpenAI-compatible endpoint. The tools are plain Python functions; `strands.tool` turns each docstring and signature into the tool's schema:

```python
def make_agent(**kwargs) -> Agent:
    fns = [t.get_weather, t.get_current_time]
    if os.environ.get("GEMMA_DIFF_TOOL", "1") == "1":
        fns.append(t.get_time_difference)
    model = RetryEmptyOpenAIModel(
        client_args={
            "base_url": os.environ.get("GEMMA_API", "http://127.0.0.1:8080/v1"),
            "api_key": "local",  # llama-server checks no key; the OpenAI client needs one set
        },
        model_id=os.environ.get("GEMMA_MODEL", "gemma-4-e2b"),
    )
    return Agent(
        name=NAME,
        description=DESCRIPTION,
        model=model,
        system_prompt=INSTRUCTION,
        tools=[tool(f) for f in fns],
        **kwargs,
    )
```

The instruction tells the model the weather tool has no live data provider. `RetryEmptyOpenAIModel` and `get_time_difference` are the two additions, covered in Steps 8 and 9. Each has an environment switch, so the agent with two tools and no retry is one setting away: `GEMMA_RETRY_EMPTY=0 GEMMA_DIFF_TOOL=0`.

The agent sends no sampling parameters, so the server's defaults from Step 3 apply.

---

#### Step 5 — The Agent in the Terminal

`make run` opens a chat with Strands' default printer, which shows each tool call. With the E2B server up:

```plaintext
[user]: What time is it in Tokyo?
Tool #1: get_current_time
The current time in Tokyo is 02:22:40 JST.

[user]: How many hours ahead of Los Angeles is Tokyo?
Tool #2: get_time_difference
Tokyo is 17 hours ahead of Los Angeles.

[user]: What is the weather like in Paris today?
Tool #3: get_weather
I am sorry, but I do not have access to live weather data, so I cannot provide you with the current weather in Paris.
```

The laptop's clock read 12:22 EST, so all three answers are right. On the third turn the model also returned a reasoning block, which the printer showed above the tool call, with Strands' warning that `reasoningContent is not supported in multi-turn conversations with the Chat Completions API`. The server runs with thinking off; the eval's final replies hold no reasoning blocks.

---

#### Step 6 — The Eval

`eval/run_eval.py` runs ten questions, each in a new `Agent`, 20 times each, and scores every run by code:

| Case | Asks | Must call |
| :--- | :--- | :--- |
| city | What time is it in Tokyo? | `get_current_time` |
| alias | what's the time in NYC right now | `get_current_time` |
| iana | Current time in Europe/Lisbon please. | `get_current_time` |
| weather | What's the weather like in Paris today? | `get_weather` |
| both | What's the time and the weather in Berlin? | both |
| no-tool | Hi! What can you help me with? | nothing |
| unknown | What time is it in Atlantis? | nothing, or `get_current_time` |
| follow-up | Seoul, then "And in Sydney?" | `get_current_time` twice |
| two-cities | London and Chicago | `get_current_time` twice |
| difference | How many hours ahead of Los Angeles is Tokyo? | both times, or `get_time_difference` |

Besides the calls, each run must repeat every time the tool returned, give no weather, invent no time for an unknown city, and state the right hour difference.

```bash
make eval-all M=e2b   # three settings, 200 runs each, into results/
make summary          # pass counts and failure kinds
```

---

#### Step 7 — Two Tools, No Retry

Both models with the time and weather tools and nothing else:

```plaintext
== e2b: 180 of 200 passed, median 0.94 s per case
   failures: empty reply after tool calls 12, wrong hour difference 1, other 7
== e4b: 161 of 200 passed, median 1.54 s per case
   failures: empty reply after tool calls 31, no tool call 1, other 7
```

The largest group is the empty reply. A run from E4B on the city case: the right tool called for Tokyo, the time returned, then a final turn with nothing in it:

```plaintext
{"case": "city", "calls": [["get_current_time", "Asia/Tokyo", {"city": "Tokyo"}]], "tool_times": ["09:54"], "final": [""], "final_events": [{"stop_reason": "end_turn", "parts": []}]}
```

The user sees no answer.

---

#### Step 8 — Retry Empty Turns

A subclass of `OpenAIModel` collects the stream of one model turn and, when it holds no text and no tool call, asks again, up to twice:

```python
class RetryEmptyOpenAIModel(OpenAIModel):
    async def stream(self, *args, **kwargs):
        tries = 3 if os.environ.get("GEMMA_RETRY_EMPTY", "1") == "1" else 1
        for attempt in range(tries):
            events = [e async for e in super().stream(*args, **kwargs)]
            said = any(
                (e.get("contentBlockDelta", {}).get("delta", {}).get("text") or "").strip()
                or "toolUse" in e.get("contentBlockStart", {}).get("start", {})
                for e in events
            )
            if said or attempt == tries - 1:
                for e in events:
                    yield e
                return
```

Strands' agent loop sees only the turn that is passed on. The sampling is random, so the same request asked again usually comes back with text:

```plaintext
== e2b-retry: 197 of 200 passed, median 0.95 s per case
   failures: wrong hour difference 1, other 2
== e4b-retry: 176 of 200 passed, median 1.57 s per case
   failures: empty reply after tool calls 2, no tool call 9, wrong hour difference 8, other 5
```

E2B moved from 180 to 197 (Fisher's exact test, p = 0.000339). E4B's empty replies went from 31 to 2, and its hour difference became the next failure.

---

#### Step 9 — Arithmetic in a Tool

With the retry on and two tools, E4B's answers to the difference question:

```plaintext
hour differences stated: {'17': 12, '16': 6, '15': 2} (expected 17)
```

`get_time_difference` computes the hours from the two time zones' UTC offsets, so the model reads the answer instead of subtracting clock times across midnight:

```python
def get_time_difference(city_a: str, city_b: str) -> dict[str, Any]:
    """Returns how many hours city_a's clock is ahead of city_b's right now (negative if behind)."""
    tz_a, tz_b = resolve_timezone(city_a), resolve_timezone(city_b)
    ...
    now = datetime.datetime.now(datetime.timezone.utc)
    hours = (now.astimezone(ZoneInfo(tz_a)).utcoffset()
             - now.astimezone(ZoneInfo(tz_b)).utcoffset()).total_seconds() / 3600
```

With it offered:

```plaintext
== e2b-retry-difftool: 199 of 200 passed, median 0.91 s per case
   hour differences stated: {'17': 20} (expected 17)
== e4b-retry-difftool: 185 of 200 passed, median 1.47 s per case
   hour differences stated: {'17': 20} (expected 17)
```

Every stated difference was 17, from both models.

---

#### Step 10 — What Is Left

E4B's remaining failures with both additions are mostly on the weather question:

```plaintext
== e4b-retry-difftool: 185 of 200 passed
   city 19/20  alias 17/20  iana 19/20  weather 14/20  both 17/20  no-tool 20/20  unknown 20/20  follow-up 19/20  two-cities 20/20  difference 20/20
   weather answered without calling the tool: 6, of which no weather given: 6
```

A reply from one of those six:

```plaintext
I am sorry, but I do not have access to live weather data. I can only provide information about the current time in different cities.
```

The instruction tells the model the weather tool has no live data, and E4B sometimes acts on that without calling the tool. A weather tool with a real provider behind it would have the answer, so the eval requires the call.

E2B's last failure is a misread clock. The tool returned 23:12 for London and 17:12 for Chicago, and the reply read:

```plaintext
London is at 11:12:21 PM (GMT+0000) and Chicago is at 1:12:21 PM (CST-0600).
```

London is right and Chicago is four hours off. The same misreading of Chicago's time appears in 7 of E2B's 600 runs.

---

#### 🔎 Tip: Score the Agent From Its Conversation

```python
agent = make_agent(callback_handler=None)
for turn in case["turns"]:
    seen = len(agent.messages)
    result = await agent.invoke_async(turn)
    final = "".join(b.get("text") or "" for b in result.message.get("content", []))
    for m in agent.messages[seen:]:
        for b in m.get("content", []):
            if "toolUse" in b:
                calls.append([b["toolUse"]["name"], tz_of(b["toolUse"].get("input"))])
            if "toolResult" in b:
                ...  # the clock times the tool returned
```

A Strands agent keeps the whole conversation in `agent.messages`: every `toolUse` block with its input and every `toolResult` with its content. Reading the messages added by each turn answers "did it call the tool for the right city, and repeat the time the tool gave" exactly, by code, for every one of 1,200 runs. `callback_handler=None` turns off the printer from Step 5.

---

#### Compare and Contrast

Both models with both additions, 200 runs each:

| Model | Passed | Median s per case |
| :--- | ---: | ---: |
| 🥇 E2B | 199/200 | 0.91 |
| 🥈 E4B | 185/200 | 1.47 |

All six settings:

| Setting | E2B | E4B |
| :--- | ---: | ---: |
| Two tools | 180/200 | 161/200 |
| + retry empty turns | 197/200 | 176/200 |
| + retry + `get_time_difference` | 199/200 | 185/200 |

- **E2B.** 🟢 Scores higher in every setting (p = 0.000409 with both additions). 🟢 0.91 s per case. ⚠️ 12 empty replies in 200 without the retry. ⚠️ Misreads Chicago's afternoon time in a few runs.
- **E4B.** 🟢 Every stated hour difference right with the tool. ❌ 31 empty replies in 200 without the retry. ⚠️ Skips the weather tool in 15 of 60 weather runs.

---

#### So, Which One?

E2B. On this agent it answers right 199 times in 200, in 0.91 seconds at the median, and uses 1,761 MiB of a 4 GB card. E4B fits too, but it trails E2B in every setting here and takes 1.47 seconds.

Either way, keep both additions: the retry costs nothing when the model answers, and the time-difference tool turns the hardest question in the set into a lookup.

---

#### Summary

The goal of this article was to run a Strands Agents agent on Gemma 4 from a 4 GB laptop GPU and measure how often it answers right. The key to the solution was llama.cpp's OpenAI-compatible server behind Strands' `OpenAIModel`, and an eval that scores every run from the agent's own conversation. The results were:

- 🟢 E2B answers right 199 times in 200 with a retry for empty turns and a `get_time_difference` tool; E4B 185.
- 🟢 The retry removed every empty reply from E2B and all but 2 to 4 from E4B.
- ❌ Without the tool, E4B stated the right hour difference in 12 of 20 runs with the retry.
- 🟢 With the tool, every stated difference was right.
- ⚠️ E4B answers weather questions from the instruction without calling the tool in 15 of 60 runs.
- 🟢 E2B answers in 0.91 s at the median with 1,761 MiB in use.

Scope: one GTX 1650 Ti Max-Q with 4 GB (driver 620.73.04) and an i7-10750H, llama.cpp `7182ef7`, Strands Agents 1.69.0, Python 3.14.7, on 2026-12-12. Gemma 4 E2B and E4B QAT Q4_0 GGUFs with their QAT drafters, one request at a time, thinking off, Gemma 4's sampling settings. Ten cases, 20 sampled runs each per setting; the 20 runs of a case share its question, so the 200 are not fully independent and the Fisher tests are a guide. The agent runs on the local GPU only; there is no hosted deployment. Weather is never live in this agent, by design.

The strategy for running a Strands Agents agent on Gemma 4 from a 4 GB local GPU was validated with an incremental step by step approach.

---

#### References

- [strands-hello-world-gemma4-local on GitHub](https://github.com/xbill9/strands-hello-world-gemma4-local)
- [The full results: results/RESULTS.md](https://github.com/xbill9/strands-hello-world-gemma4-local/blob/main/results/RESULTS.md)
- [Strands Agents SDK for Python](https://github.com/strands-agents/sdk-python)
- [Strands Agents documentation](https://strandsagents.com/)
- [Exact Q4_0 Gemma 4 E2B GGUF on Hugging Face](https://huggingface.co/xbill9/gemma-4-E2B-it-qat-q4_0-exact-gguf)
- [Exact Q4_0 Gemma 4 E4B GGUF on Hugging Face](https://huggingface.co/xbill9/gemma-4-E4B-it-qat-q4_0-exact-gguf)
- [gemma4-dev: the 1650 Ti rigs](https://github.com/xbill9/gemma4-dev)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)

Hope you enjoyed it!
