#!/usr/bin/env python3
"""Cross-build the v59 package list (gcc, Debian's own flags) and keep every .s file.

    python3 -m oracle.harness.func.build_packages            # resumes: cells already in the cache are skipped
    python3 -m oracle.harness.func.build_packages test2      # the second list, into its own cache

Writes <cache>/<package>-amd64-gcc/ and v59/builds.json (version, files, or the reason a package failed).
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import sys
import time
from pathlib import Path

from realworld.benign_debian import BuildSkip, build_package, read_packages

HERE = Path(__file__).resolve().parent / "v59"
CACHE = Path.home() / "specexec_realworld/debian_asm_v59"
WORK = Path.home() / "specexec_realworld/debian_v59"


def one(pkg: str, cache: Path = CACHE) -> dict:
    d, t = cache / f"{pkg}-amd64-gcc", time.time()
    if not (d / "version.txt").exists():
        try:
            build_package(pkg, "amd64", "gcc", "trixie", WORK, cache=cache, timeout=1500)
        except BuildSkip as e:
            print(f"FAILED {pkg}: {e.reason} ({time.time() - t:.0f}s)", flush=True)
            return {"package": pkg, "failed": e.reason, "detail": e.detail[-600:]}
    r = {"package": pkg, "version": (d / "version.txt").read_text().strip(), "files": len(list(d.rglob("*.s"))),
         "partial": (d / "partial.txt").exists()}
    print(f"ok {pkg} {r['version']} {r['files']} files{' (partial)' if r['partial'] else ''} ({time.time() - t:.0f}s)", flush=True)
    return r


def main(which: str = "") -> None:
    tail = f"_{which}" if which else ""
    pkgs, cache = read_packages(HERE / f"packages{tail}.txt"), CACHE.with_name(CACHE.name + tail)
    with cf.ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(lambda p: one(p, cache), pkgs))
    (HERE / f"builds{tail}.json").write_text(json.dumps(rows, indent=1) + "\n")
    print(f"{sum('version' in r for r in rows)} of {len(rows)} packages built")


if __name__ == "__main__":
    main(*sys.argv[1:2])
