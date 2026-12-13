# The ADK hello world agent on Strands Agents, against Gemma 4 served on a local GPU by llama.cpp

AGENTS := agents
M ?= e2b
MATCH ?= 1
PRE := $(if $(filter 0,$(MATCH)),native-,)
EVAL = GEMMA_MODEL=gemma-4-$(M) GEMMA_MATCH_ADK=$(MATCH) python3 eval/run_eval.py

.PHONY: help install serve stop run eval eval-all summary report lint format test weather

help:
	@echo "make install          pip install the requirements (system python3, no venv)"
	@echo "make serve [M=e4b]    serve Gemma 4 E2B (default) or E4B on :8080 in the background"
	@echo "make stop             stop the llama.cpp server"
	@echo "make run              chat with the agent in the terminal"
	@echo "make eval [M=e4b]     run the 10-case eval 20 times into results/\$$M-retry-difftool.jsonl"
	@echo "make eval-all [M=e4b] [MATCH=0]  plain, + retry, + retry + get_time_difference; MATCH=0 sends Strands' own request into results/native-*"
	@echo "make summary          pass counts and failure kinds for every results/*.jsonl"
	@echo "make report           write results/RESULTS.md, beside the ADK rig's results"
	@echo "make weather         how often E4B calls get_weather, per request shape"
	@echo "make lint | format | test"

install:
	pip install -r requirements.txt

serve:
	mkdir -p logs
	setsid nohup ./serve.sh $(M) > logs/server-$(M).log 2>&1 < /dev/null &
	@for i in $$(seq 120); do curl -sf localhost:8080/health >/dev/null && echo "gemma-4-$(M) up on :8080" && exit 0; sleep 1; done; echo "server not up, see logs/server-$(M).log"; exit 1

stop:
	-pkill -x llama-server

run:
	cd $(AGENTS) && GEMMA_MODEL=gemma-4-$(M) GEMMA_MATCH_ADK=$(MATCH) python3 -m hello_gemma

eval:
	mkdir -p results logs
	$(EVAL) results/$(PRE)$(M)-retry-difftool.jsonl 20 | tee logs/$(PRE)eval-$(M)-retry-difftool.out

eval-all:
	mkdir -p results logs
	GEMMA_RETRY_EMPTY=0 GEMMA_DIFF_TOOL=0 $(EVAL) results/$(PRE)$(M).jsonl 20 | tee logs/$(PRE)eval-$(M).out
	GEMMA_RETRY_EMPTY=1 GEMMA_DIFF_TOOL=0 $(EVAL) results/$(PRE)$(M)-retry.jsonl 20 | tee logs/$(PRE)eval-$(M)-retry.out
	GEMMA_RETRY_EMPTY=1 GEMMA_DIFF_TOOL=1 $(EVAL) results/$(PRE)$(M)-retry-difftool.jsonl 20 | tee logs/$(PRE)eval-$(M)-retry-difftool.out

summary:
	python3 eval/summary.py

weather:
	cd eval && python3 weather.py

report:
	cd eval && python3 report.py

lint:
	ruff check agents eval tests
	bash -n serve.sh

format:
	ruff format agents eval tests

test:
	python3 -m unittest discover -s tests -v
