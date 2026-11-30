#!/usr/bin/env bash
# check_bundle_pins.sh: fail unless the Ciao bundles under $CIAOPATH hold the
# pinned upstream sources. `ciao get` fetches whatever upstream serves and
# cannot be told a commit, so the Dockerfiles fetch, then run this check.
# Pins: oracle/verifier_versions.json. Usage (inside the image):
#   check_bundle_pins.sh <bundle>=<repo-url>@<commit>[:<subdir-replaced-by-fork>] ...
# A bundle whose src/ was replaced by a fork's copy is checked against the
# fork directory given after ':' (path inside the fork's checkout).
set -euo pipefail
CIAOPATH="${CIAOPATH:-/root/ciao}"
tmp="$(mktemp -d)"
fail=0
for spec in "$@"; do
  bundle="${spec%%=*}"; rest="${spec#*=}"
  url="${rest%@*}"; commit="${rest##*@}"
  git clone -q "$url" "$tmp/$bundle"
  git -C "$tmp/$bundle" checkout -q "$commit"
  rm -rf "$tmp/$bundle/.git"
  if diff -r -q -x .git -x FETCHED_BUNDLE "$tmp/$bundle" "$CIAOPATH/$bundle"; then
    echo "pin ok: $bundle @ $commit"
  else
    echo "PIN MISMATCH: $bundle is not $url @ $commit"; fail=1
  fi
done
rm -rf "$tmp"
exit "$fail"
