#!/usr/bin/env bash
# Build kernel-only certificate modules one at a time (keeps memory low).
# Usage: bash scripts/build_kernel.sh CWKernel/Best646 CWKernel.Best646
set -euo pipefail
export PATH=$HOME/.elan/bin:$PATH
dir=$1; prefix=$2; total0=$(date +%s)
n=$(ls "$dir"/Part*.lean | wc -l)
for ((j=0; j<n; j++)); do
  s=$(date +%s); lake build "$prefix.Part$j" 2>&1 | grep -E '✔|✖|error' | tail -3
  echo "Part$j $(( $(date +%s)-s ))s"
done
s=$(date +%s); lake build "$prefix.Main" 2>&1 | grep -E '✔|✖|error' | tail -3
echo "Main $(( $(date +%s)-s ))s"
echo "TOTAL $(( $(date +%s)-total0 ))s"
