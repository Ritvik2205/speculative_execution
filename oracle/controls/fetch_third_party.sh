#!/bin/bash
# Fetch the third-party control sources at pinned commits into oracle/controls/third_party/.
# That directory is gitignored: third-party files are read, never committed, never executed.
#   spectector-benchmarks: Kocher's 15 Spectre V1 examples, sources and compiled assembly
#   spectector:            the tool's own regression tests and their expected output
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p third_party
fetch () { # name url commit
  if [ ! -d "third_party/$1/.git" ]; then git clone -q "$2" "third_party/$1"; fi
  git -C "third_party/$1" fetch -q origin "$3" 2>/dev/null || true
  git -C "third_party/$1" -c advice.detachedHead=false checkout -q "$3"
  echo "$1 $(git -C "third_party/$1" rev-parse HEAD)"
}
fetch spectector-benchmarks https://github.com/spectector/spectector-benchmarks a2e0dbc9d58f1f43d43fe6328c69d931b92f82ad
fetch spectector            https://github.com/spectector/spectector            839bec7d96cd5b3387377cb42d26eb8ad55ecd4c
