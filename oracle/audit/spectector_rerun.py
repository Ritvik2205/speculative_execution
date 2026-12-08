"""Spectector on the injected pairs: the second run, and the pair-side verdicts.

The injected pairs were labelled by Spectector (upstream image, no -v) on the
tainted victim (gen/synth/spectector_gadgets.py, render_spec_gate_tainted) in
the zero world (zero_world_conf). The first run's programs, configurations
and stats are stored in oracle/build/gate_min/oracle/build/; their stdout was
not kept. Prereg section 2, step 2: a static or symbolic verifier runs once,
plus one re-run to confirm it is deterministic. This module

  bundle   collects every program a pair side needs (leak side: victim t7 and
           its attacker-free control t11; safe side: t7) into one tar plus
           shard lists, for oracle/audit/spectector_rerun.sbatch;
  collect  judges both runs with the current judge (rules J1-J3) and writes
           one verdict per pair side for oracle.audit.run --spectector.

Rule J3: the configuration is the one the sample's own source declares
(`/* spectector-conf: zero_world_v1 */` in the rendered victim); nothing is
written or tuned for the audit.

Side verdict (from the label rule in eval/pairs/build.py):
  t7 leak, t11 safe -> model_leak (the leak depends on the attacker)
  t7 leak, t11 leak -> abstain (a leak with no attacker: an escape from the
                       concrete world, not a V1 leak)
  t7 safe           -> safe
  otherwise         -> t7's verdict (abstain / unrunnable)
Run 1 and run 2 giving different side verdicts -> flaky.

    python3 -m oracle.audit.spectector_rerun bundle --out ~/specexec_jobs/spec_rerun --shards 40
    python3 -m oracle.audit.spectector_rerun collect --results eval/cluster_out/spec_rerun \
        --out oracle/audit/inputs/injected_spectector.jsonl
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from oracle.audit import sources as S  # noqa: E402
from oracle.translate import asm as _asm  # noqa: E402
from oracle.translate.spectector_verdict import (ABSTAIN, LEAK, SAFE, UNRUNNABLE, Judgement, judge,  # noqa: E402
                                                 judge_unfinished, parse_stats)

BUILD = ROOT / "oracle/build/gate_min/oracle/build"
FILES = ["eval/pairs/data/pairs_injected.jsonl", "eval/pairs/data/v2/pairs_injected2_train.jsonl",
         "eval/pairs/data/v2/pairs_injected2_val.jsonl", "eval/pairs/data/v2/pairs_injected2_test.jsonl"]
_STEM = re.compile(r"^(?:gen_spec_)?(.+_V1(t7|t11)_([0-9a-f]{16}))\.s$")
VERSION = "spectector@sha256:68fcf2433080958a334473bad2b004a440c6cce0935795ab01404977ab83307e"


def index(build: Path = BUILD) -> dict:
    """(victim, sha1[:16]) -> stem of a stored program with a conf (first by name)."""
    out = {}
    for f in sorted(build.iterdir()):
        m = _STEM.match(f.name)
        if m and (build / f"{m.group(1)}.conf").exists():
            out.setdefault((m.group(2), m.group(3)), m.group(1))
    return out


def needed(pairs, idx):
    """side -> {(victim, stem)} needed, and the list of missing programs."""
    need, missing = {}, []
    for p in pairs:
        for side, victims in (("leak", ("t7", "t11")), ("safe", ("t7",))):
            k = p[f"{side}_key"]
            got = {}
            for v in victims:
                st = idx.get((v, k[:16]))
                (got.__setitem__(v, st) if st else missing.append((k, v)))
            need[(side, k)] = got
    return need, missing


def cmd_bundle(a):
    pairs = S.load_pairs(FILES)
    idx = index()
    need, missing = needed(pairs, idx)
    stems = sorted({st for got in need.values() for st in got.values()})
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out / "programs.tar", "w") as t:
        for st in stems:
            for ext in (".s", ".conf"):
                t.add(BUILD / f"{st}{ext}", arcname=f"{st}{ext}")
    shards = [stems[i::a.shards] for i in range(a.shards)]
    for i, sh in enumerate(shards):
        (out / f"shard_{i:03d}.txt").write_text("\n".join(sh) + "\n")
    (out / "manifest.json").write_text(json.dumps({"programs": len(stems), "shards": a.shards,
                                                   "missing": missing, "pairs": len(pairs)}, indent=1))
    print(f"{len(stems)} programs in {a.shards} shards; {len(missing)} missing -> {out}")


def judge_files(js: Path | None, out: Path | None, rc: Path | None, src: Path) -> Judgement:
    a = _asm.assemble(src.read_text())          # the translate runner's gate: no verdict on text
    if not a.ok:                                # no assembler accepts as x86 (APX included)
        return Judgement(UNRUNNABLE, reasons=[f"does not assemble: {a.error}"])
    stdout = out.read_text(errors="replace") if out and out.exists() else ""
    code = rc.read_text().strip() if rc and rc.exists() else "0"
    if code != "0" or not (js and js.exists()):
        return judge_unfinished(stdout, code, vuln_class="SPECTRE_V1")
    return judge(parse_stats(js.read_text()), stdout, program_text=src.read_text())


def side_verdict(t7: str | None, t11: str | None, side: str) -> tuple[str, str]:
    if t7 is None:
        return "unrunnable", "no stored program"
    if side == "leak" and t7 == LEAK:
        if t11 == SAFE:
            return "model_leak", "leaks on the tainted victim, safe without the attacker"
        if t11 == LEAK:
            return ABSTAIN, "leaks without the attacker too: an escape from the concrete world"
        return ABSTAIN, f"attacker-free control is {t11}"
    if t7 == LEAK:
        return "model_leak", "leaks on the tainted victim"
    return t7, f"tainted victim: {t7}"


def cmd_collect(a):
    pairs = S.load_pairs(FILES)
    need, _ = needed(pairs, index())
    res = Path(a.results)
    per_run = {}
    for st in {st for got in need.values() for st in got.values()}:
        src = BUILD / f"{st}.s"
        r1 = judge_files(BUILD / f"{st}.json", None, None, src)      # stored first run: no stdout kept
        d = res / st
        r2 = judge_files(d.with_suffix(".json"), d.with_suffix(".out"), d.with_suffix(".rc"), src) \
            if d.with_suffix(".rc").exists() else None
        per_run[st] = (r1, r2)
    c = collections.Counter()
    with open(a.out, "w") as f:
        for (side, k), got in sorted(need.items()):
            runs = []
            for i in (0, 1):
                t7 = per_run[got["t7"]][i] if "t7" in got else None
                t11 = per_run[got["t11"]][i] if "t11" in got else None
                if t7 is None or (side == "leak" and t11 is None and "t11" in got):
                    runs.append(None)
                    continue
                runs.append(side_verdict(t7.verdict, t11.verdict if t11 else None, side))
            if runs[1] is None:
                v, why = "unrunnable", ["second run missing: determinism not confirmed"]
            elif runs[0][0] != runs[1][0]:
                v, why = "flaky", [f"run 1: {runs[0][0]} ({runs[0][1]}); run 2: {runs[1][0]} ({runs[1][1]})"]
            else:
                v, why = runs[1][0], [runs[1][1]] + (per_run[got["t7"]][1].reasons if "t7" in got else [])
            c[(side, v)] += 1
            f.write(json.dumps({"key": k, "side": side, "verdict": v, "reasons": why,
                                "verifier_version": VERSION,
                                "programs": got, "conf_source": "zero_world_v1 (declared by the rendered victim)"}) + "\n")
    for k, v in sorted(c.items()):
        print(k, v)


def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("bundle")
    b.add_argument("--out", required=True)
    b.add_argument("--shards", type=int, default=40)
    c = sp.add_parser("collect")
    c.add_argument("--results", required=True)
    c.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    {"bundle": cmd_bundle, "collect": cmd_collect}[a.cmd](a)


if __name__ == "__main__":
    main()
