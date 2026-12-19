"""Spectector on the hard-negative probe set (prereg amendment 2026-12-19, second, item 5).

All 48 programs of oracle/controls/hard_negatives/expanded/manifest.json, upstream
Spectector, entry `gadget`, the source's own zero_world_v1 configuration (rule J3:
the rendered victim declares it), judge rules J1-J3, two runs at 3600 s on the
cluster; a split between the runs is flaky. Only the tainted victim (attacker on)
is run, as the amendment says; no attacker-free control.

  bundle   translate locally (the runner's prepare(): assemble + normalize) and
           write programs.tar + shard lists for oracle/audit/spectector_rerun.sbatch
  collect  judge both runs' outputs with the runner's judge and write
           oracle/audit/inputs/hard_negatives_spectector.jsonl

    python3 -m oracle.audit.hard_negatives_spectector bundle --out ~/specexec_jobs/hx_spec --shards 12
    # cluster: two array jobs, DEST=.../hx_spec_r1 and .../hx_spec_r2, TIMEOUT=3600
    python3 -m oracle.audit.hard_negatives_spectector collect --r1 eval/cluster_out/hx_spec_r1 \
        --r2 eval/cluster_out/hx_spec_r2
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from gen.synth.spectector_gadgets import ZERO_WORLD, zero_world_conf  # noqa: E402
from oracle.translate.spectector_run import Sample, prepare  # noqa: E402
from oracle.translate.spectector_verdict import judge, judge_unfinished, parse_stats  # noqa: E402

MANIFEST = ROOT / "oracle/controls/hard_negatives/expanded/manifest.json"
OUT = ROOT / "oracle/audit/inputs/hard_negatives_spectector.jsonl"
TIMEOUT = 3600


def stem(pid: str) -> str:
    return pid.split("/", 1)[1]                      # own/HX-hn_x__b8 -> HX-hn_x__b8


def cmd_bundle(a):
    progs = json.loads(MANIFEST.read_text())["programs"]
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    stage = out / "src"
    stage.mkdir(exist_ok=True)
    early, stems = {}, []
    for p in progs:
        s = Sample(stem(p["id"]), (ROOT / p["path"]).read_text(), "gadget", "SPECTRE_V1",
                   zero_world_conf(), f"source declares {ZERO_WORLD}")
        r, text = prepare(s, "upstream")
        if r is not None:
            early[p["id"]] = r.to_dict()
            continue
        (stage / f"{s.sample_id}.s").write_text(text)
        (stage / f"{s.sample_id}.conf").write_text(s.conf)
        stems.append(s.sample_id)
    with tarfile.open(out / "programs.tar", "w") as t:
        for st in stems:
            for ext in (".s", ".conf"):
                t.add(stage / f"{st}{ext}", arcname=f"{st}{ext}")
    for i in range(a.shards):
        (out / f"shard_{i:03d}.txt").write_text("\n".join(stems[i::a.shards]) + "\n")
    (out / "manifest.json").write_text(json.dumps({"programs": len(stems), "shards": a.shards,
                                                   "early": early, "entry": "gadget"}, indent=1))
    print(f"{len(stems)} programs in {a.shards} shards; {len(early)} stopped before the run -> {out}")


def _judge(d: Path, st: str, src: str) -> dict:
    out = d / f"{st}.out"
    stdout = out.read_text(errors="replace") if out.exists() else ""
    rc = (d / f"{st}.rc").read_text().strip() if (d / f"{st}.rc").exists() else "?"
    js = d / f"{st}.json"
    if rc != "0" or not js.exists():
        j = judge_unfinished(stdout, rc, vuln_class="SPECTRE_V1")
        return {"verdict": j.verdict, "reasons": j.reasons[:2], "rc": rc}
    j = judge(parse_stats(js.read_text()), stdout, program_text=src, vuln_class="SPECTRE_V1")
    return {"verdict": j.verdict, "reasons": j.reasons[:2], "rc": rc}


def _untar(d: Path) -> None:
    for t in d.glob("shard_*.tar"):
        with tarfile.open(t) as f:
            f.extractall(d, filter="data")


def cmd_collect(a):
    bundle = Path(a.bundle).expanduser()
    meta = json.loads((bundle / "manifest.json").read_text())
    r1, r2 = Path(a.r1), Path(a.r2)
    _untar(r1), _untar(r2)
    ver = "spectector upstream, cluster apptainer sif (sha256 prefix in each job log)"
    rows = []
    for p in json.loads(MANIFEST.read_text())["programs"]:
        st = stem(p["id"])
        base = {"id": p["id"], "mechanism": p["mechanism"], "variant": p["variant"], "expected": p["expected"],
                "timeout": TIMEOUT, "verifier_version": ver}
        if p["id"] in meta["early"]:
            e = meta["early"][p["id"]]
            rows.append({**base, "verdict": e["verdict"], "runs": [e["verdict"]] * 2, "reasons": e["reasons"][:2]})
            continue
        src = (bundle / "src" / f"{st}.s").read_text()
        a1, a2 = _judge(r1, st, src), _judge(r2, st, src)
        v = a1["verdict"] if a1["verdict"] == a2["verdict"] else "flaky"
        rows.append({**base, "verdict": "model_leak" if v == "leak" else v,
                     "runs": [a1["verdict"], a2["verdict"]], "reasons": a1["reasons"]})
    OUT.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(collections.Counter((r["expected"], r["verdict"]) for r in rows))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("bundle")
    b.add_argument("--out", required=True)
    b.add_argument("--shards", type=int, default=12)
    c = sp.add_parser("collect")
    c.add_argument("--bundle", default="~/specexec_jobs/hx_spec")
    c.add_argument("--r1", required=True)
    c.add_argument("--r2", required=True)
    a = ap.parse_args(argv)
    {"bundle": cmd_bundle, "collect": cmd_collect}[a.cmd](a)


if __name__ == "__main__":
    main()
