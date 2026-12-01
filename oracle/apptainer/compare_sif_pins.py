#!/usr/bin/env python3
"""Compare check_sif_pins.sbatch output with the pinned local images.

For each .sif: do its bundle files equal those of the pinned image (same
relative paths, same sha256), and do its Ciao commit and Z3 version match?

    python3 oracle/apptainer/compare_sif_pins.py sif_pins_<job>.out
"""
from __future__ import annotations

import collections
import json
import re
import subprocess
import sys

IMAGES = {"spectector": "specdiscover-spectector:pinned",
          "spectector_combined": "specdiscover-spectector-combined:pinned"}
BUNDLES = ("concolic", "muasm_translator", "spectector")


def image_files(tag: str) -> tuple[dict, str, str]:
    script = ("for b in " + " ".join(BUNDLES) + "; do (cd /root/ciao/$b && find . -path ./.git -prune -o "
              "-type f -not -name FETCHED_BUNDLE -print | sort | xargs sha256sum | sed \"s|^|FILE $b |\"); done; "
              "for f in /root/ciao/build/bin/* /opt/ciao/build/bin/* /usr/local/bin/z3 /usr/local/bin/run-spectector; do "
              "[ -f \"$f\" ] && sha256sum \"$f\" | sed \"s|^|BIN |\"; done; "
              "echo ciao_commit: $(git -C /opt/ciao rev-parse HEAD); echo z3: $(/usr/local/bin/z3 --version)")
    out = subprocess.run(["docker", "run", "--rm", "--platform", "linux/amd64", tag, "bash", "-c", script],
                         capture_output=True, text=True).stdout
    return parse_inside(out)


def parse_inside(text: str) -> tuple[dict, str, str]:
    files, ciao, z3 = {}, "", ""
    for line in text.splitlines():
        if line.startswith("BIN "):
            _, h, p = line.split(None, 2)
            files[f"bin:{p}"] = h
        elif line.startswith("FILE "):
            _, b, h, p = line.split(None, 3)
            files[f"{b}/{p[2:]}"] = h
        elif line.startswith("ciao_commit:"):
            ciao = line.split(":", 1)[1].strip()
        elif line.startswith("z3:"):
            z3 = line.split(":", 1)[1].strip()
    return files, ciao, z3


def main(path: str) -> int:
    text = open(path).read()
    ref = {name: image_files(tag) for name, tag in IMAGES.items()}
    pins = json.load(open("oracle/verifier_versions.json"))["verifiers"]
    result = {}
    for block in text.split("=== SIF ")[1:]:
        sif = block.splitlines()[0].strip()
        sha = re.search(r"^sha256: (\w+)", block, re.M).group(1)
        mtime = re.search(r"^mtime: (.+?)  size", block, re.M).group(1)
        files, ciao, z3 = parse_inside(block.split("--- inside", 1)[1])
        verdicts = {}
        for name, (rf, rciao, rz3) in ref.items():
            diff = sorted(k for k in set(rf) | set(files) if rf.get(k) != files.get(k))
            verdicts[name] = {"files": len(files), "differing_files": len(diff), "first_diffs": diff[:5],
                              "ciao_match": ciao == rciao, "z3_match": z3 == rz3}
        same = [n for n, v in verdicts.items() if v["differing_files"] == 0 and v["ciao_match"] and v["z3_match"]]
        result[sif] = {"sha256": sha, "mtime": mtime, "ciao_commit": ciao, "z3": z3,
                       "matches_pinned_image": same[0] if same else None, "detail": verdicts}
        print(f"{sif}\n  sha256 {sha}\n  mtime {mtime}\n  ciao {ciao[:12]}  z3 {z3}\n"
              f"  same sources as pinned image: {same[0] if same else 'NONE'}")
        for n, v in verdicts.items():
            print(f"    vs {n}: {v['differing_files']} differing of {v['files']} files, ciao {v['ciao_match']}, z3 {v['z3_match']} {v['first_diffs'][:3]}")
    json.dump(result, open(path + ".compare.json", "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
