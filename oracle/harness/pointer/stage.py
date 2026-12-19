"""Stage the planted-pointer front end for the i5 (Mac side).

Prereg amendment 2026-12-13 (second to fourth). Writes <out>/:
  core/core.{c,h}       shared harness core, from branch harness/poc (not merged here yet)
  pointer/pointer.c     this front end
  run_pointer.sh        the i5 launcher (one sudo)
  programs/<b>/{victim.s,syms.s,params.txt}
  jobs.json             {staged_from, jobs: [{id, b, role, transmit_kind, expected, K, needs_page0}]}

Only programs the lift calls wrappable are staged. Controls first (gate), then the injected
programs if --programs is given.

    python3 -m oracle.harness.pointer.stage --lift oracle/harness/pointer/results/controls_lift.jsonl \
        [--programs oracle/harness/pointer/results/injected_lift.jsonl] \
        [--hard-negatives oracle/controls/hard_negatives/expanded/manifest.json] --out build/pointer_stage
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from oracle.archleak import tainted as T

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONTROLS = HERE / "controls" / "controls.json"


def world_symbols(text: str) -> dict[str, int]:
    """The addresses oracle/archleak/tainted.assemble pins the program's undefined symbols to
    (same enumeration, so the lift's world and the i5's world agree)."""
    with tempfile.TemporaryDirectory() as d:
        s, o = Path(d, "g.s"), Path(d, "g.o")
        s.write_text(T._RIPSYM.sub(lambda m: m.group(1) if not m.group(1).startswith(".L") else m.group(0), text))
        r = subprocess.run([f"{T.LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)],
                           capture_output=True, text=True)
        if r.returncode:
            raise ValueError(r.stderr)
        und = [l.split()[-1] for l in subprocess.run([f"{T.LLVM}/llvm-nm", "-u", str(o)], capture_output=True,
                                                     text=True).stdout.splitlines() if l.strip()]
    fixed = {"sz": T.SZ, "arr": T.ARR}
    return {n: fixed.get(n, T.OTHER + 0x100 * i) for i, n in enumerate(sorted(set(und)))}


def params(r: dict) -> str:
    lines = [f"mode {r['mode']} x {r['x']} page0 {int(r['needs_page0'])} train {len(r['train_xs'])}",
             " ".join(map(str, r["train_xs"])), f"K {r['K']}"]
    lines += [f"{a['value'] & (2**64 - 1):x} {a['line_addr']:x}" for a in r["alphabet"]]
    return "\n".join(lines) + "\n"


def stage_one(out: Path, jid: str, src: Path, r: dict, extra: dict) -> dict:
    b = re.sub(r"[^A-Za-z0-9_.-]", "_", jid)
    d = out / "programs" / b
    d.mkdir(parents=True, exist_ok=True)
    text = src.read_text()
    (d / "victim.s").write_text(text)
    syms = world_symbols(text)
    (d / "syms.s").write_text("".join(f".globl {n}\n.set {n}, {a:#x}\n" for n, a in sorted(syms.items())))
    (d / "params.txt").write_text(params(r))
    return {"id": jid, "b": b, "K": r["K"], "needs_page0": r["needs_page0"], "mode": r["mode"],
            "transmit_kind": r["transmit_kind"], "lift_broken": r.get("lift_broken", False), **extra}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--lift", required=True, help="lift output for the controls")
    ap.add_argument("--programs", help="lift output for the injected programs")
    ap.add_argument("--hard-negatives", metavar="MANIFEST",
                    help="hard-negative probe set (prereg amendment 2026-12-19, second): manifest.json; "
                         "its lift.jsonl is read from the same directory")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    (out / "core").mkdir(parents=True)
    (out / "pointer").mkdir()
    for f in ("core.c", "core.h", "sym.h"):
        (out / "core" / f).write_text(subprocess.run(["git", "show", f"harness/poc:oracle/harness/core/{f}"],
                                                     cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    shutil.copy(HERE / "pointer.c", out / "pointer" / "pointer.c")
    shutil.copy(HERE / "run_pointer.sh", out / "run_pointer.sh")

    ctl = {c["id"].split("/", 1)[1]: c for c in json.loads(CONTROLS.read_text())}
    jobs, skipped = [], []
    for r in map(json.loads, open(a.lift)):
        c = ctl[r["key"]]
        if r["status"] != "wrappable":
            skipped.append({"id": c["id"], "lift": r["status"], "reason": r.get("reason")})
            continue
        jobs.append(stage_one(out, c["id"], ROOT / c["file"], r,
                              {"role": c["role"], "expected": c["expected"], "control_kind": c["transmit_kind"]}))
    if a.programs:
        for r in map(json.loads, open(a.programs)):
            if r["status"] != "wrappable":
                continue
            jobs.append(stage_one(out, "injected/" + r["key"], ROOT / r["program"], r, {"role": None}))
    if a.hard_negatives:
        import hashlib
        man = Path(a.hard_negatives)
        progs = {p["id"].split("HX-", 1)[1]: p for p in json.loads(man.read_text())["programs"]}
        for r in map(json.loads, open(man.parent / "lift.jsonl")):
            p = progs[r["key"]]
            if hashlib.sha256((ROOT / p["path"]).read_bytes()).hexdigest() != p["sha256"]:
                raise SystemExit(f"{p['id']}: file does not match the frozen manifest hash")
            if r["status"] != "wrappable":
                skipped.append({"id": p["id"], "lift": r["status"], "reason": r.get("reason")})
                continue
            jobs.append(stage_one(out, p["id"], ROOT / p["path"], r,
                                  {"role": None, "expected": p["expected"], "mechanism": p["mechanism"],
                                   "variant": p["variant"]}))
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    (out / "jobs.json").write_text(json.dumps({"staged_from": sha, "jobs": jobs, "not_staged": skipped}, indent=1))
    print(f"staged {len(jobs)} jobs ({sum(j['role'] is not None for j in jobs)} controls); "
          f"{len(skipped)} not wrappable; page 0 needed by {sum(j['needs_page0'] for j in jobs)}")


if __name__ == "__main__":
    main()
