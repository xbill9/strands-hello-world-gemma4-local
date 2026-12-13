#!/bin/bash
# E2B matched, then E4B matched and native, then E2B back on :8080.
set -e
cd ~/strands-hello-world-gemma4-local
make eval-all M=e2b MATCH=1
make serve M=e4b
make eval-all M=e4b MATCH=1
make eval-all M=e4b MATCH=0
make serve M=e2b
