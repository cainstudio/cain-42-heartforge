#!/usr/bin/env bash
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
MODE="${1:---quick}"
start_ns=$(date +%s%N)
pass=0; fail=0; notrun=0
run_check(){ local name="$1"; shift; local t0=$(date +%s%N); if "$@" >/tmp/cain_hf_${name}.out 2>&1; then local t1=$(date +%s%N); echo "PASS  ${name} ($(( (t1-t0)/1000000 ))ms)"; pass=$((pass+1)); else local rc=$?; local t1=$(date +%s%N); echo "FAIL  ${name} rc=${rc} ($(( (t1-t0)/1000000 ))ms) see /tmp/cain_hf_${name}.out"; fail=$((fail+1)); fi }
run_check "current_file_hashes" sha256sum --strict --quiet -c SHA256SUMS
run_check "publication_status_validator_runs" python3 tools/validate_publication_status.py
if [ "$MODE" = "--full" ]; then
  run_check "smoke_tests" python3 tests/test_smoke.py
else
  echo "NOT_RUN smoke_tests (use --full)"; notrun=$((notrun+1))
fi
end_ns=$(date +%s%N); total_ms=$(( (end_ns-start_ns)/1000000 ))
echo "CAIN-42 HEARTFORGE QUICK VERIFY"
echo "mode=$MODE commit=$(git rev-parse HEAD 2>/dev/null || echo unknown)"
echo "python=$(python3 --version 2>&1)"
echo "elapsed_ms=${total_ms}"
echo "summary: PASS=${pass} FAIL=${fail} NOT_RUN=${notrun}"
if [ $fail -eq 0 ]; then echo "VERDICT=PASS (specific checks only; NOT scientific validation; NOT external replication)"; exit 0; fi
echo "VERDICT=FAIL"; exit 1
