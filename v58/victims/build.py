#!/usr/bin/env python3
"""Compile victims.c with gcc and clang at five levels and write the functions as func_v1 candidates.

    python3 -m v58.victims.build          # oracle/build/v58_victims/functions.jsonl
    python3 -m v58.victims.build victims2 # the second set, oracle/build/v58_victims2/functions.jsonl
    python3 -m oracle.harness.func.census <functions> --out <census>
    python3 -m oracle.harness.func.lift --functions <functions> --census <census> --out <lift>
    python3 -m oracle.harness.func.stage_func --functions <functions> --lift <lift> --out <stage>

The compilers are those of the Debian builds (gcc 14.2 and clang 19 in the toolchain image).
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from oracle.harness.func import corpus
from realworld.asm import extract_named_functions
from realworld.toolchain import IMAGE

V58 = Path(__file__).resolve().parents[1]
LEVELS = ("O0", "O1", "O2", "O3", "Os")
DEBIAN = "-g -fstack-protector-strong -fstack-clash-protection -fcf-protection"     # dpkg's hardening, at -O2
SCRIPT = r"""
cd /out
for o in O0 O1 O2 O3 Os; do
  x86_64-linux-gnu-gcc -$o -fno-builtin -S /src/victims.c -o gcc-$o.s
  clang --target=x86_64-linux-gnu -$o -fno-builtin -S /src/victims.c -o clang-$o.s
done
x86_64-linux-gnu-gcc -O2 $DEBIAN -fno-builtin -S /src/victims.c -o gcc-O2deb.s
{ x86_64-linux-gnu-gcc --version | head -1; clang --version | head -1; } > versions.txt
"""


def main(which="victims"):
    HERE, OUT = V58 / which, V58.parent / f"oracle/build/v58_{which}"
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(["docker", "run", "--rm", "-e", f"DEBIAN={DEBIAN}", "-v", f"{HERE}:/src:ro", "-v", f"{OUT}:/out",
                    IMAGE, "bash", "-ec", SCRIPT], check=True)
    src = (HERE / "victims.c").read_text()
    names = set(re.findall(r"^[a-z][\w \*]*?\b(\w+)\([^;]*\) \{$", src, re.M))
    rows, why, seen = [], collections.Counter(), set()
    for p in sorted(OUT.glob("*.s")):
        cc, opt = p.stem.split("-")
        fs = extract_named_functions(p.read_text().replace(".LBB", ".Lbb"))      # corpus.clean drops gcc's debug .LBB
        assert names == set(fs), names ^ set(fs)
        for name, lines in sorted(fs.items()):
            v, info = corpus.victim(lines, name)
            if not v:
                why[info] += 1
                continue
            h = hashlib.sha1("\n".join(v).encode()).hexdigest()
            if (name, h) in seen:
                why["same text as another build"] += 1
                continue
            seen.add((name, h))
            rows.append({"id": f"{which}:{name}:{cc}-{opt}:{h[:8]}", "package": f"v58{which}", "file": p.name, "function": name,
                         "compiler": cc, "opt": f"{cc}-{opt}", "flags": DEBIAN if opt == "O2deb" else "", "text": v,
                         "edits": info, "calls": sum(".Lout_call" in l and ":" not in l for l in v), "text_sha1": h})
    (OUT / "functions.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print((OUT / "versions.txt").read_text().strip())
    print(f"{len(names)} C functions, {len(rows)} distinct builds; left out: {dict(why)}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
