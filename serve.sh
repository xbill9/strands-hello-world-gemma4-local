#!/bin/bash
# Serve Gemma 4 E2B or E4B on the local GPU with llama.cpp's OpenAI-compatible server.
#   ./serve.sh e2b|e4b      (port 8080; stops any running llama-server first)
#   GGUF=/path/x.gguf        serve that file in place of the rig's (e.g. Google's own QAT GGUF)
#   DRAFT=0                  no drafter (default 1: the rig's QAT assistant, draft-mtp)
# Sampling defaults are Gemma 4's generation_config (temperature 1.0, top-k 64, top-p 0.95).
# Paths and draft lengths come from the gemma4-dev 1650 Ti rigs' tpu.env.
set -eu
M=${1:-e2b}
case $M in
  e2b) ENV=$HOME/gemma4-dev/local-llamacpp-1650ti-2b-q4_0/tpu.env ;;
  e4b) ENV=$HOME/gemma4-dev/local-llamacpp-1650ti-4b-q4_0/tpu.env ;;
  *) echo "usage: $0 e2b|e4b"; exit 2 ;;
esac
get() { grep "^$1=" "$ENV" | cut -d= -f2- | tr -d '"'; }
CTX=${CTX:-32768}
GGUF=${GGUF:-$(get MODEL_PATH)}
SPEC=()
[ "${DRAFT:-1}" = 1 ] && SPEC=(-md "$(get SPEC_DRAFT_MODEL)" --spec-type draft-mtp -ngld all --spec-draft-n-max "$(get SPEC_DRAFT_N_MAX)")
pkill -x llama-server 2>/dev/null && while pgrep -x llama-server >/dev/null; do sleep 1; done
exec "$(get LLAMA_SERVER_BIN)" -m "$GGUF" --alias "gemma-4-$M" \
  --host 127.0.0.1 --port 8080 -ngl 99 -c "$CTX" -fa 1 -t 6 -tb 12 --parallel 1 \
  --jinja --reasoning off --metrics --temp 1.0 --top-k 64 --top-p 0.95 "${SPEC[@]}"
