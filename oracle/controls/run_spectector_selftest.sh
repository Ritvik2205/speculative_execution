#!/usr/bin/env bash
# Run Spectector's own regression script inside our pinned Spectector image and
# compare its output with the expected-output file upstream ships.
#
# Uses the copy of the tests that is inside the image (the image's src/ and
# tests/ were checked to be byte-identical to spectector/spectector at
# 839bec7d). Nothing is written to the repo. Prints the diff and its line count.
#
#   bash oracle/controls/run_spectector_selftest.sh
set -uo pipefail
IMAGE="${SPECEXEC_SPECTECTOR_IMAGE:-ghcr.io/ritvik2205/specdiscover-spectector:pinned}"
docker run --rm --platform linux/amd64 "$IMAGE" bash -c '
  eval "$(/opt/ciao/build/bin/ciao-env --sh)"
  export PATH=/root/ciao/build/bin:/opt/ciao/build/bin:$PATH
  cp -r /root/ciao/spectector/tests /tmp/t && cd /tmp/t
  bash runtests.sh >/dev/null 2>&1
  echo "runtests_exit=$?"
  echo "lines_got=$(wc -l < test_results.txt) lines_expected=$(wc -l < test_results.txt-ok)"
  sha256sum test_results.txt test_results.txt-ok
  diff test_results.txt test_results.txt-ok
  echo "diff_lines=$(diff test_results.txt test_results.txt-ok | grep -c "^[<>]")"
'
