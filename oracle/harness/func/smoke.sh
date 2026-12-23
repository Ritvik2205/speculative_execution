#!/bin/bash
# Build every staged job with the launcher's flags and run a few calls in an x86-64 container (Mac).
# Finds build errors, crashes and bad parameter files. No timing, so never a verdict.
#   bash oracle/harness/func/smoke.sh <stage>
set -eu
S=$(cd "$1" && pwd)
docker run --rm --platform linux/arm64 -v "$S:/s:ro" -v specexec_smoke:/o specexec-toolchain bash -c '
  rm -rf /o/*; cd /s; F="-O1 -no-pie -static -DSMOKE -Wall -Wl,-Ttext-segment=0x40000000 -Wl,-z,noexecstack -Icore"
  x86_64-linux-gnu-gcc $F -c -o /o/p.o pointer/pointer.c; x86_64-linux-gnu-gcc $F -c -o /o/c.o core/core.c
  ls programs | xargs -P 4 -I{} x86_64-linux-gnu-gcc $F -o /o/{} /o/p.o /o/c.o programs/{}/victim.s programs/{}/syms.s'
docker run --rm --platform linux/amd64 -v "$S:/s:ro" -v specexec_smoke:/o debian:trixie bash -c '
  cd /s; one() { for t in 1 2; do timeout 60 /o/$1 --name $1 --params programs/$1/params.txt --test $t --cpu 0 --seed 7 --trials 2 --rounds 3 > /tmp/$1.$t 2>&1 \
      && grep -q "\"ran\":1" /tmp/$1.$t || echo "BAD $1 test $t: $(tail -c 200 /tmp/$1.$t)"; done; }
  export -f one; ls programs | xargs -P 4 -I{} bash -c "one {}"; echo "smoke done: $(ls programs | wc -l) jobs"'
docker volume rm specexec_smoke > /dev/null
