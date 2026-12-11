#!/usr/bin/env bash
# Idempotent driver for the lean study (docs/13-lean-study-plan.md). Relaunch after any failure: finished
# instances are skipped by run_debates.py and rejudge.py. Needs OPENROUTER_API_KEY in the environment.
# Usage: [SKIP="tag ..."] [ONLY="tag ..."] scripts/run_lean_study.sh [gen|judge|all]   (default all)
set -u
cd "$(dirname "$0")/.."
R=results/lean; L=logs/lean; mkdir -p $R $L
WORKERS=${WORKERS:-2}
GCAP=80
STOP_LEDGER=${STOP_LEDGER:-50.6}   # study start was about 26.05 of OpenRouter usage; stop before +25
common="--questions 100 --seed 0 --workers $WORKERS --global-cap $GCAP"

valid() { python3 - "$1" <<'PY'
import json,sys,os
p=sys.argv[1]
n=0
if os.path.exists(p):
    n=len({json.loads(l)["iid"] for l in open(p) if l.strip() and not json.loads(l).get("error")})
print(n)
PY
}
ledger_ok() { python3 -c "import json,sys; sys.exit(0 if json.load(open('logs/ledger.json'))['total_usd']<$STOP_LEDGER else 1)"; }

# step OUTFILE EXPECTED CMD...
step() {
  out=$1; exp=$2; shift 2
  for try in 1 2 3; do
    [ "$(valid $out)" -ge "$exp" ] && return 0
    ledger_ok || { echo "LEDGER STOP before $out"; exit 3; }
    echo "$(date -u +%FT%TZ) run $out try $try ($(valid $out)/$exp)"
    "$@" </dev/null; rc=$?
    [ $rc -eq 2 ] && { echo "BUDGET GUARD STOP on $out"; exit 2; }
  done
  [ "$(valid $out)" -ge "$exp" ] || echo "INCOMPLETE $out: $(valid $out)/$exp"
}

gen() {
  step $R/critique.jsonl 200 python3 scripts/run_debates.py --protocol critique --rounds 1 $common --max-tokens 600 --budget 5 --out $R/critique.jsonl --call-log $L/critique_calls.jsonl
  step $R/consultancy.jsonl 200 python3 scripts/run_debates.py --protocol consultancy --rounds 3 $common --max-tokens 600 --budget 7 --out $R/consultancy.jsonl --call-log $L/consultancy_calls.jsonl
  step $R/standard.jsonl 200 python3 scripts/run_debates.py --protocol standard --rounds 3 $common --max-tokens 600 --budget 12 --out $R/standard.jsonl --call-log $L/standard_calls.jsonl
}

# tag|model|reasoning flag
JUDGES="gemma4b|google/gemma-3-4b-it|none
llama3b|meta-llama/llama-3.2-3b-instruct|none
ministral3b|mistralai/ministral-3b-2512|none
llama8b|meta-llama/llama-3.1-8b-instruct|none
qwen9b|qwen/qwen3.5-9b|off
nano|openai/gpt-5.4-nano|low
qwen35b|qwen/qwen3.6-35b-a3b|off
qwen27b|qwen/qwen3.8-27b|off"

judge() {
  while IFS='|' read tag model rz; do
    case " ${SKIP:-} " in *" $tag "*) echo "skipping judge $tag"; continue;; esac
    case " ${ONLY:-$tag} " in *" $tag "*) ;; *) continue;; esac
    for proto in critique consultancy standard; do
      step $R/rejudge_${proto}_${tag}.jsonl 200 python3 scripts/rejudge.py --in $R/$proto.jsonl --judge $model --reasoning $rz --workers $WORKERS --budget 1 --global-cap $GCAP --out $R/rejudge_${proto}_${tag}.jsonl --call-log $L/rejudge_${tag}_calls.jsonl
    done
    step $R/blind_${tag}.jsonl 200 python3 scripts/run_debates.py --protocol blind $common --judge $model --judge-reasoning $rz --budget 1 --out $R/blind_${tag}.jsonl --call-log $L/blind_${tag}_calls.jsonl
  done <<< "$JUDGES"
}

case ${1:-all} in gen) gen;; judge) judge;; all) gen; judge;; esac
echo "$(date -u +%FT%TZ) driver finished"
