#!/usr/bin/env bash
# Every case, both arms: bash all.sh <cases> <out> <model> <round numbers...>   (P=4 checks at a time; finished ones are skipped)
here=$(cd "$(dirname "$0")" && pwd); cases=$1; out=$2; export MODEL=$3; shift 3
for n in "$@"; do for c in "$cases"/*/; do for a in plain zen; do echo "$a $(basename "$c") $n"; done; done; done |
  xargs -P "${P:-4}" -L 1 python3 "$here/run.py" "$cases" "$out"
