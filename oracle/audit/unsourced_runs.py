"""Verifier runs on the source programs of the assumed and unsourced rows.

Ticket "Audit of assumed and unsourced rows"
(.scratch/label-verification-replan/issues/14-unsourced-rows-audit.md). Runs
only; nothing here reads a row's label or joins a verdict to a row. The join
is oracle/audit/unsourced_report.py, after the PHT round 1 report.

Who runs on what follows the round 1 voters (prereg amendment 2026-12-08,
fourth) and the Spectector judge (rules J1-J3):

  family                 class         verifier                          entry / policy
  spectector-benchmarks  V1 (PHT)      Spectector upstream               the config shipped next to the
                                                                         program (the Spectector paper's, J3)
  fastspec               V1 (PHT)      Spectector upstream               victim_function, default policy
  safeside               V1 (PHT)      Spectector upstream               the demo's leak function, default policy
  safeside               V2 (BTI)      Spectector-Combined -v 2          (abstains without endbr)
  safeside               RSB           Spectector-Combined -v 5          (model leak only, abstains on safe)
  c_vulns                V1 / V2       upstream / Combined -v 2          pc 0, default policy

Not run, no round 1 Spectector voter: SafeSide V4 (store bypass: harness only),
c_vulns MDS / L1TF (Revizor only), RETBLEED / INCEPTION / BHI (no verifier).
The harness and Revizor need the i5 and are not run here.

SafeSide: the translation layer assembles ELF only, and the programs that
match the ingested windows (oracle/build/ext/safeside_asm, Apple clang, Mach-O)
do not assemble there. Spectector judges a Linux rebuild of the same demo
sources (oracle/build/ext/safeside_asm_elf, Debian clang 19.1.7, same flags);
each row records that. The c_vulns programs that are Mach-O (Apple clang) are
rebuilt the same way from their C sources in c_vulns/c_code/{enhanced,generated}_variants
(oracle/build/ext/c_vulns_asm_elf, same -O level); function order matches the
ingested file. spectre_1_x86.s is already ELF and runs as ingested.

Every program runs twice (prereg section 2, step 2: one re-run to confirm a
static verifier is deterministic); different verdicts make it flaky. Runs that
end unrunnable at the 300 s limit get one more pair of runs at 3600 s, as the
conformance samples L-1 and L-2 did.

Broken check (prereg section 2, step 1): oracle/archleak/contract.py on the
programs that follow Kocher's victim(x) contract (spectector-benchmarks with
a named entry, fastspec). SafeSide and c_vulns have no victim(x) contract:
broken check not run.

    python3 -m oracle.audit.unsourced_runs [--jobs 6]

Writes oracle/audit/inputs/unsourced_spectector.jsonl and
oracle/audit/inputs/unsourced_broken.jsonl: program ids, verdicts and the
judge's first reason only (third-party program text is never written there).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from oracle.audit.unsourced import FS_DATASET, KOCHER, SAFESIDE_ASM  # noqa: E402

TABLE = ROOT / "oracle/audit/inputs/unsourced_programs.jsonl"
OUT_SPEC = ROOT / "oracle/audit/inputs/unsourced_spectector.jsonl"
OUT_BROKEN = ROOT / "oracle/audit/inputs/unsourced_broken.jsonl"
SAFESIDE_ELF = ROOT / "oracle/build/ext/safeside_asm_elf"
C_VULNS_ELF = ROOT / "oracle/build/ext/c_vulns_asm_elf"
VERSIONS = {"SPECTRE_V1": None, "SPECTRE_V2": "2", "SPECTRE_RSB": "5"}
# SafeSide leak functions, read from the demo sources (mangled names in the rebuild).
SAFESIDE_ENTRY = ("_ZL8LeakByte", "_Z16Ret2specLeakBytev", "_ZL8LeakBytev")


def sid(fam: str, prog: str) -> str:
    return re.sub(r"\W", "_", f"{fam}/{prog}")


def safeside_entry(text: str) -> str | None:
    labels = re.findall(r"^([A-Za-z_$][\w.$]*):", text, re.M)
    for want in SAFESIDE_ENTRY:
        for lab in labels:
            if lab.startswith(want):
                return lab
    return "main" if "main" in labels else None


def jobs() -> list[dict]:
    """One job per (program, class): what to run and how."""
    rows = [json.loads(l) for l in TABLE.open()]
    seen, out = set(), []
    for r in rows:
        fam, prog, cls = r["family"], r["program"], r["class"]
        if not r["program_on_disk"] or (fam, prog, cls) in seen:
            continue
        if fam == "spectector-benchmarks" and r["round1_sample"]:
            continue                                  # already a round 1 sample
        if fam not in ("spectector-benchmarks", "fastspec", "safeside", "c_vulns"):
            continue
        seen.add((fam, prog, cls))
        j = {"program_id": f"{fam}/{prog}", "family": fam, "class": cls, "sample_id": sid(fam, prog),
             "versions": VERSIONS.get(cls, "skip"), "entry": None, "conf": None, "conf_source": None,
             "build": "as ingested", "contract": False}
        if j["versions"] == "skip":
            j["not_run"] = f"no round 1 Spectector voter for {cls}"
        if fam == "spectector-benchmarks":
            p = KOCHER / prog
            cfg = (p.parent / "config").read_text()
            j.update(path=str(p), conf=cfg, conf_source=f"spectector-benchmarks:{Path(prog).parent}/config",
                     entry=re.search(r"entries\(\[(\w+)\]\)", cfg).group(1))
            j["contract"] = j["entry"] != "0"
        elif fam == "fastspec":
            p = FS_DATASET / prog.split("dataset/", 1)[-1]
            has = re.search(r"^victim_function:", p.read_text(), re.M)
            j.update(path=str(p), entry="victim_function" if has else None, contract=bool(has))
        elif fam == "safeside":
            p = SAFESIDE_ELF / Path(prog).name
            j.update(path=str(p), entry=safeside_entry(p.read_text()),
                     build="Linux rebuild, Debian clang 19.1.7 (oracle/build/ext/safeside_asm_elf)")
        else:
            j.update(path=str(ROOT / prog))
            if (ROOT / prog).read_text().lstrip().startswith(".section\t__TEXT"):
                j.update(path=str(C_VULNS_ELF / Path(prog).name),
                         build="Linux rebuild, Debian clang 19.1.7 (oracle/build/ext/c_vulns_asm_elf)")
            if cls not in ("SPECTRE_V1", "SPECTRE_V2"):
                continue                              # no Spectector voter; not listed
        out.append(j)
    return out


def _spectector(batch_jobs: list[dict], versions, timeout: int, batch: str) -> list[dict]:
    from oracle.translate.spectector_run import Sample, run_batch
    ss = [Sample(j["sample_id"], Path(j["path"]).read_text(), None if j["entry"] == "0" else j["entry"],
                 j["class"], j["conf"], j["conf_source"]) for j in batch_jobs]
    return [r.to_dict() for r in run_batch(ss, versions, timeout=timeout, batch=batch)]


def run_all(js: list[dict], tag: str, timeout: int, n_jobs: int) -> dict[str, dict]:
    """Run every job once; returns sample_id -> result dict."""
    groups: dict = collections.defaultdict(list)
    for j in js:
        groups[(j["family"], j["versions"])].append(j)
    chunks = []
    for (fam, v), g in groups.items():
        size = max(1, -(-len(g) // max(1, n_jobs)))
        for k in range(0, len(g), size):
            chunks.append((g[k:k + size], v, f"unsourced_{tag}_{fam}_v{v or 'up'}_{k // size}"))
    out = {}
    with cf.ThreadPoolExecutor(n_jobs) as ex:
        for res in ex.map(lambda c: _spectector(c[0], c[1], timeout, c[2]), chunks):
            for r in res:
                out[r["sample_id"]] = r
    return out


def _timed_out(r: dict) -> bool:
    return r["verdict"] == "unrunnable" and r.get("spectector", {}).get("status") in ("timeout", "killed") \
        or (r["verdict"] == "unrunnable" and any("137" in x or "time limit" in x for x in r["reasons"]))


def broken(js: list[dict], n_jobs: int) -> list[dict]:
    from oracle.archleak.contract import check_program, version
    ver = version()
    todo = [j for j in js if j["contract"] and j["family"] in ("spectector-benchmarks", "fastspec")]

    def one(j):
        r = check_program(Path(j["path"]).read_text(), j["entry"])
        return {"program_id": j["program_id"], "class": j["class"], "verdict": r["verdict"],
                "reasons": r["reasons"], "faulting_inputs": r["faulting_inputs"], "verifier_version": ver}
    with cf.ThreadPoolExecutor(n_jobs) as ex:
        out = list(ex.map(one, todo))
    for j in js:
        if not (j["contract"] and j["family"] in ("spectector-benchmarks", "fastspec")):
            out.append({"program_id": j["program_id"], "class": j["class"], "verdict": "not_run",
                        "reasons": ["no victim(x) contract"]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--skip-spectector", action="store_true")
    ap.add_argument("--skip-broken", action="store_true")
    ap.add_argument("--families", nargs="+",
                    help="rerun Spectector for these families only; keep the other rows of the output")
    a = ap.parse_args(argv)
    js = jobs()
    runnable = [j for j in js if "not_run" not in j]
    kept = {}
    if a.families:
        kept = {(x["program_id"], x["class"]): l for l in OUT_SPEC.open() for x in [json.loads(l)]
                if x["family"] not in a.families}
        runnable = [j for j in runnable if j["family"] in a.families]
    print(f"{len(js)} (program, class) jobs, {len(runnable)} with a Spectector voter", file=sys.stderr)

    if not a.skip_spectector:
        r1 = run_all(runnable, "r1", 300, a.jobs)
        r2 = run_all(runnable, "r2", 300, a.jobs)
        slow = [j for j in runnable if _timed_out(r1[j["sample_id"]]) or _timed_out(r2[j["sample_id"]])]
        if slow:
            print(f"{len(slow)} timed out at 300 s; rerunning at 3600 s", file=sys.stderr)
            r1.update(run_all(slow, "r1long", 3600, a.jobs))
            r2.update(run_all(slow, "r2long", 3600, a.jobs))
        with OUT_SPEC.open("w") as f:
            for j in js:
                if (j["program_id"], j["class"]) in kept:
                    f.write(kept[(j["program_id"], j["class"])])
                    continue
                rec = {k: j[k] for k in ("program_id", "family", "class", "versions", "entry",
                                         "conf_source", "build")}
                if "not_run" in j:
                    rec.update(verdict="not_run", reasons=[j["not_run"]])
                else:
                    a1, a2 = r1[j["sample_id"]], r2[j["sample_id"]]
                    v = a1["verdict"] if a1["verdict"] == a2["verdict"] else "flaky"
                    v = "model_leak" if v == "leak" else v
                    rec.update(verdict=v, runs=[a1["verdict"], a2["verdict"]],
                               reasons=a1["reasons"][:1], fidelity=a1["translation"].get("fidelity"),
                               timeout=3600 if j in slow else 300,
                               verifier_version=a1["verifier_version"])
                f.write(json.dumps(rec) + "\n")
        # coverage only: judged (leak or safe) vs not, per family
        cov = collections.Counter()
        for l in OUT_SPEC.open():
            x = json.loads(l)
            cov[(x["family"], "judged" if x["verdict"] in ("model_leak", "safe") else x["verdict"])] += 1
        for k, n in sorted(cov.items()):
            print(f"  {k[0]:22} {k[1]:12} {n}", file=sys.stderr)

    if a.skip_broken:
        return
    with OUT_BROKEN.open("w") as f:
        for r in broken(js, a.jobs):
            f.write(json.dumps(r) + "\n")
    print(collections.Counter(json.loads(l)["verdict"] for l in OUT_BROKEN.open()), file=sys.stderr)


if __name__ == "__main__":
    main()
