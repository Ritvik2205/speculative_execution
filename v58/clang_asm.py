#!/usr/bin/env python3
"""Clang assembly of the Debian packages whose gcc assembly is already cached.

Most packages do not configure under the clang cross shim of realworld/benign_debian.py. So the package is
built with gcc as there, and every preprocessed file that build leaves (`-save-temps`) is compiled once more
with clang at -O2 and at -O0. The two compilers then see the same source.
That build has dpkg's hardening off: its fortified headers use builtins clang does not have. Files clang rejects are counted.
Output: <cache>/<package>-amd64-clangI-{O2,O0}/asm/**.s, plus version.txt, snapshot.txt and counts.txt.

    python3 -m v58.clang_asm [packages...]
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import shutil
import subprocess
import time
import uuid
from pathlib import Path

from realworld import benign_debian as B

# the training packages only: the seven packages with a leaking real function stay out (v58/SPEC.md)
PACKAGES = ("lua5.4 libpng1.6 expat less libuv1 make-dfsg dash pcre2 cjson libsodium libyaml zlib lz4 json-c bzip2").split()
HARVEST = "# harvest every .s the compiler emitted"
CLANG = r"""
ok=0; bad=0
find . -name '*.i' ! -name 'conftest*' > /tmp/i.txt
# clang knows __malloc__ without arguments only
xargs -a /tmp/i.txt sed -i -E 's/__attribute__ \(\(__malloc__ \([^()]*\)\)\)//g; s/__attribute__ \(\(malloc \([^()]*\)\)\)//g'
for O in O2 O0; do
  # gcc's own _FloatN types; clang wants names it knows. -x c so that these macros apply
  F="-D_Float32=float -D_Float64=double -D_Float32x=double -D_Float64x=__typeof__(0.0L) -D_Float128=__float128"
  export O CELL F
  xargs -a /tmp/i.txt -P 4 -I{} sh -c '
    d=/work/$CELL/clang-$O/$(dirname "{}"); mkdir -p "$d"
    timeout 120 clang --target=x86_64-linux-gnu -$O -w -Wno-everything -fPIC -fno-verbose-asm -S -x c $F "{}" \
      -o "$d/$(basename "{}" .i).s" 2>/dev/null || echo "{}" >> /work/$CELL/clang-$O.bad'
done
wc -l < /tmp/i.txt > /work/$CELL/clang.total
"""


def build(pkg: str) -> str:
    t, cell = time.time(), f"{pkg}-amd64-clangI"
    if all((B.DEFAULT_CACHE / f"{cell}-{o}/version.txt").exists() for o in ("O2", "O0")):
        return f"cached {pkg}"
    d = B.DEFAULT_WORK / cell
    B._rm(d)
    # a missing build dependency need not stop the compile: record it and go on
    sh = B.BUILD_SH.replace('|| fail "build_dep"', '|| { echo build_dep >> /work/$CELL/notes.txt; $APT install -y debhelper dh-autoreconf cmake pkgconf >/dev/null 2>&1; }').replace(HARVEST, CLANG + HARVEST, 1)
    assert sh.count("clang-$O.bad") == 1
    name = f"specexec-deb-{uuid.uuid4().hex[:8]}"
    env = dict(PKG=pkg, ARCH="amd64", CC="gcc", SNAPSHOT="trixie", CELL=cell, TRIPLE=B.TRIPLE["amd64"],
               OPT="default", HARDENING="off", JOBS="4")
    try:
        subprocess.run(["docker", "run", "--rm", "--name", name, "-v", f"{B.DEFAULT_WORK}:/work",
                        *[x for k, v in env.items() for x in ("-e", f"{k}={v}")], B.IMAGE, "bash", "-c", sh],
                       capture_output=True, text=True, timeout=1500)
    except subprocess.TimeoutExpired:
        return f"skip {pkg}: timeout"
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    fail = B.DEFAULT_WORK / f"{cell}.fail"
    why = fail.read_text().strip() if fail.exists() else ""
    fail.unlink(missing_ok=True)
    n = {}
    for o in ("O2", "O0"):
        src = d / f"clang-{o}"
        files = [p for p in src.rglob("*.s") if p.stat().st_size] if src.exists() else []
        n[o] = len(files)
        if files:
            out = B.DEFAULT_CACHE / f"{cell}-{o}"
            shutil.rmtree(out, ignore_errors=True)
            for p in files:
                q = out / "asm" / p.relative_to(src)
                q.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(p, q)
            (out / "counts.txt").write_text(f"compiled {len(files)} of {(d / 'clang.total').read_text().strip()} preprocessed files\n")
            (out / "snapshot.txt").write_text("trixie")
            (out / "version.txt").write_text((d / "version.txt").read_text().strip())
    msg = f"{'ok' if n['O2'] else 'skip'} {pkg}: {n} {why} {(d / 'clang.total').read_text().strip() if (d / 'clang.total').exists() else ''} files, {time.time() - t:.0f} s"
    if n["O2"]:
        B._rm(d)
    return msg


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("packages", nargs="*")
    a = ap.parse_args(argv)
    with cf.ThreadPoolExecutor(2) as ex:
        for m in ex.map(build, a.packages or PACKAGES):
            print(m, flush=True)


if __name__ == "__main__":
    main()
