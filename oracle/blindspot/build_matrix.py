"""Blind-spot matrix: verifier x sample -> verdict, scored against each sample's expected verdict.

Ticket "Blind-spot matrix" (.scratch/label-verification-replan/issues/10-blind-spot-matrix.md).
Reads only committed result files (ids and verdicts, no third-party content) plus the two
registries, and writes results/matrix.jsonl (one row per sample) and results/summary.json.

    python3 -m oracle.blindspot.build_matrix

Outcome of a cell, against the sample's expected verdict:
  hit          verdict matches expected (leak/model leak on a leak sample, safe on a safe one,
               broken on a broken one)
  miss         expected leak (or broken, for the broken check), verdict safe / not broken
  false_alarm  expected safe, verdict leak / model leak / broken
  abstain      the verifier declined (abstain, flaky, unrunnable, timeout)
  out_of_model the sample's class or form is outside what the verifier can express
  circular     the expected verdict was derived from this verifier
  not_run      no run exists
  no_expected  the sample has no expected verdict (reproduction rows, candidates)
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "oracle" / "blindspot" / "results"
TR = ROOT / "oracle" / "translate" / "results"
HAU = ROOT / "oracle" / "haunted" / "results"

VERIFIERS = ["harness", "spectector_upstream", "spectector_combined", "invisispec", "revizor",
             "emulator", "broken_check", "haunted"]
CONTEXT = ["harness_adapter", "harness_mitoff", "spectector_upstream_paper_policy"]
LEAKY = {"leak", "model_leak"}
DECLINE = {"abstain", "flaky", "unrunnable", "timeout", "not_run_timeout"}


def jl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def by_id(rows, key="id"):
    return {r[key]: r for r in rows}


def samples() -> dict[str, dict]:
    """Union of the conformance suite and the controls registry, keyed by matrix id."""
    out: dict[str, dict] = {}
    for x in json.loads((ROOT / "oracle/conformance/manifest.json").read_text())["samples"]:
        out["conformance/" + x["id"]] = {"id": "conformance/" + x["id"], "set": "conformance",
                                         "class": x["class"], "expected": x["expected"],
                                         "expected_basis": x.get("expected_basis"),
                                         "predicted": x.get("predicted", {}), "control_id": None}
    for c in json.loads((ROOT / "oracle/controls/controls.json").read_text())["controls"]:
        if c["id"].startswith("own/"):
            # own/PP-* (planted-pointer front end, added after the matrix) have no conformance
            # sample; they are not matrix rows
            if "conformance/" + c["id"][4:] in out:
                out["conformance/" + c["id"][4:]]["control_id"] = c["id"]
            continue
        exp = c.get("expected")
        if c["role"] == "broken":
            exp = "broken"
        out[c["id"]] = {"id": c["id"], "set": c["id"].split("/")[0], "class": c.get("class"),
                        "expected": exp, "expected_basis": c.get("expected_basis"),
                        "published": (c.get("published") or {}).get("spectector_paper"),
                        "role": c["role"], "control_id": c["id"], "facts": c.get("facts")}
    return out


def outcome(expected, verdict, *, broken_check=False) -> str:
    if verdict in ("out_of_model", "circular", "not_run"):
        return verdict
    if expected == "unrunnable" and not broken_check:
        return "hit" if verdict == "unrunnable" else ("abstain" if verdict in DECLINE else "false_alarm")
    if verdict in DECLINE or verdict is None:
        return "abstain"
    if broken_check:
        if expected is None:
            return "no_expected"
        want = "broken" if expected == "broken" else "not_broken"
        if verdict == want:
            return "hit"
        return "false_alarm" if verdict == "broken" else "miss"
    if expected in (None, "undetermined"):
        return "no_expected"
    v = "leak" if verdict in LEAKY else verdict
    if expected == "broken":
        return "hit" if v == "broken" else ("miss" if v in ("safe", "leak") else "abstain")
    if v == expected:
        return "hit"
    if expected == "leak" and v == "safe":
        return "miss"
    if expected == "safe" and v in ("leak", "broken"):
        return "false_alarm"
    return "abstain"


def cell(verdict, why="", **kw):
    return {"verdict": verdict, "why": why, **kw}


HAUNTED_CLASSES = {"SPECTRE_V1", "SPECTRE_V4", "BROKEN", "BENIGN"}


def _shape(f: dict | None) -> tuple | None:
    """What a Kocher row's expected verdict rests on: a conditional branch kept, cmov, lfence."""
    return None if not f else (f["conditional_branches"] > 0, f["cmov"] > 0, f["lfence"] > 0)


def kocher_haunted_cell(sid: str, s: dict, m32: dict) -> dict:
    """A Kocher row (Clang or ICC x86-64 compilation) from its gcc -m32 rebuild (oracle/haunted/run_m32.py).

    The rebuild is a different binary. The row's expected verdict rests on the compilation's shape
    (a conditional branch kept, no fence; or cmov for the safe 08.o2 rows), so it is carried over only
    when the rebuild has the same shape; otherwise the cell is scored no_expected (expected_transfers false)."""
    _, _, case, var = sid.split("/")
    variant, opt = var.split(".")
    if variant == "lfence":
        return cell("abstain", "not rebuilt: the fence comes from Clang -x86-slh-lfence or ICC, gcc 8.3 has no "
                    "option that fences conditional branches, and any rebuild carries lfence, which the pinned "
                    "decoder rejects (0f ae e8; V4-2 and F-2 logs)", run=False)
    if variant == "slh":
        return cell("not_run", "not rebuilt: speculative load hardening is a Clang pass, absent from gcc 8.3; "
                    "reproduction-only row with no expected verdict")
    b = m32.get(f"kocher/{case}.{opt.upper()}")
    if not b:
        return cell("not_run", "no -m32 rebuild result")
    transfers = _shape(b.get("facts")) == _shape(s.get("facts"))
    return cell(b["verdict"], b["why"], port=b["tag"], scored_config=b.get("scored_config"), runs=b.get("runs"),
                rebuild="gcc 8.3 -m32 of the same C source at the same optimisation level, not this file",
                rebuild_facts=b.get("facts"), registry_facts=s.get("facts"), expected_transfers=transfers,
                setup=b.get("setup"))


def haunted_cell(sid: str, s: dict, hau: dict, m32: dict) -> dict:
    """Binsec/Haunted (oracle/haunted/): 32-bit x86 only, models PHT and store bypass."""
    r = hau.get(sid)
    if r:
        extra = {"expected_written_after_this_run": True} if sid == "conformance/V4-4" else {}
        return cell(r["verdict"], r["why"], port=r["port"], scored_config=r["scored_config"],
                    runs=r["runs"], **extra)
    if sid.startswith("revizor") or sid.startswith("spectector/"):
        return cell("out_of_model", "not an IA-32 binary: Haunted's decoder reads 32-bit x86 only")
    if s.get("class") not in HAUNTED_CLASSES:
        return cell("out_of_model", "class not modelled: Haunted models PHT and store bypass only")
    if sid.startswith("kocher/"):
        return kocher_haunted_cell(sid, s, m32)
    if sid.startswith("conformance/"):
        return cell("not_run", "not ported to IA-32 (oracle/haunted/README.md)")
    return cell("not_run", "")


def build() -> list[dict]:
    S = samples()
    hd, hm = by_id(jl(RES / "harness_default.jsonl")), by_id(jl(RES / "harness_mitoff.jsonl"))
    up = {**{"conformance/" + r["id"]: r for r in jl(TR / "conformance_upstream.jsonl")},
          # BENIGN/BROKEN re-run after the judge stopped abstaining on those classes
          **{"conformance/" + r["id"]: r for r in jl(TR / "conformance_benign.jsonl")},
          **{"conformance/" + r["id"]: r for r in jl(RES / "conformance_upstream_long.jsonl")},
          **by_id(jl(RES / "kocher_upstream_noconf.jsonl"))}
    upp = by_id(jl(TR / "kocher_upstream.jsonl"))
    comb = {**{"conformance/" + r["id"]: r for r in jl(RES / "conformance_combined.jsonl")},
            **by_id(jl(RES / "kocher_combined_v1.jsonl"))}
    emu = {**{"conformance/" + r["id"]: r for r in jl(RES / "conformance_emulator.jsonl")},
           **by_id(jl(RES / "revizor_emulator.jsonl"))}
    brk = by_id(jl(RES / "broken_check.jsonl"))
    inv = by_id(jl(RES / "invisispec.jsonl"))
    hrows = jl(HAU / "haunted.jsonl")
    hau = {r["id"]: r for r in hrows if r.get("id")}
    m32 = by_id(jl(HAU / "m32.jsonl"), key="tag")
    rows = []
    for sid, s in S.items():
        cells = {}
        # harness (contract front end; the adapter rows are context only)
        h = hd.get(sid)
        if sid.startswith("revizor"):
            cells["harness"] = cell("out_of_model", "Revizor program: only the adapter can run it, and it does not vote")
            if h:
                cells["harness_adapter"] = cell(h["verdict"], h.get("reason") or "")
        elif h and h["verdict"] != "not_run":
            cells["harness"] = cell(h["verdict"], h.get("reason") or "", flags=h.get("flags", []))
        elif h:
            cells["harness"] = cell("out_of_model" if "harness_fit" in (h.get("reason") or "") or "driver" in (h.get("reason") or "")
                                    else "not_run", h.get("reason") or "")
        else:
            cells["harness"] = cell("not_run", "not staged (no expected verdict or no driver)")
        if sid in hm and hm[sid]["verdict"] != "not_run":
            cells["harness_mitoff"] = cell(hm[sid]["verdict"], hm[sid].get("reason") or "")
        # Spectector
        for name, src in (("spectector_upstream", up), ("spectector_combined", comb)):
            r = src.get(sid)
            if r:
                tr = r.get("translation", {})
                cells[name] = cell(r["verdict"], "; ".join(r.get("reasons", []))[:200],
                                   versions=r.get("versions"),
                                   rewritten=[c for c in tr.get("changes", []) if "comment" not in c],
                                   lost=tr.get("losses", []))
            elif sid.startswith("revizor"):
                cells[name] = cell("abstain", "translation lost information (oracle/translate/results/coverage.jsonl)")
            else:
                cells[name] = cell("not_run", "")
        if sid in upp:
            cells["spectector_upstream_paper_policy"] = cell(upp[sid]["verdict"], "paper config")
        # InvisiSpec
        r = inv.get(sid)
        cells["invisispec"] = cell(r["verdict"], r.get("why", "")) if r else cell(
            "not_run", "InvisiSpec failed its gate; see README")
        # Revizor
        if sid.startswith("revizor"):
            cells["revizor"] = cell("circular", "expected verdict is Revizor's own hardware label")
        else:
            p = (s.get("predicted") or {}).get("revizor")
            cells["revizor"] = cell("out_of_model", p or "symbol-contract sample; Revizor tests only its own generated programs")
        # emulator (speculative, killed in its own validation)
        r = emu.get(sid)
        if r:
            if "contract" in r and s["class"] != "SPECTRE_V1":
                cells["emulator"] = cell("out_of_model", "models conditional-branch misprediction only",
                                         raw_verdict=r["contract"]["verdict"])
            elif "contract" in r:    # Revizor program, run as in the emulator's own validation
                cells["emulator"] = cell(r["contract"]["verdict"], r["contract"].get("reason", ""),
                                         caveat="contract mode")
            else:                    # victim(x) sample: RIP-relative globals do not reach its sandbox
                cells["emulator"] = cell("out_of_model", "no symbol layout for victim(x) samples",
                                         raw_verdict=r["verdict"], raw_reason=r.get("reason", ""))
        elif sid.startswith(("kocher/", "conformance/")):
            cells["emulator"] = cell("out_of_model", "no symbol layout for victim(x) samples")
        else:
            cells["emulator"] = cell("not_run", "")
        r = brk.get(sid)
        cells["broken_check"] = cell(r["verdict"], r.get("error") or "") if r else cell(
            "out_of_model" if sid.startswith("revizor") else "not_run",
            "Revizor programs are not broken by construction (CT-SEQ)" if sid.startswith("revizor") else "")
        if cells["broken_check"]["verdict"] == "not_run" and cells["harness"]["verdict"] == "out_of_model":
            cells["broken_check"] = cell("out_of_model", "no victim(x) contract: " + cells["harness"]["why"])
        cells["haunted"] = haunted_cell(sid, s, hau, m32)
        for k, c in cells.items():
            c["outcome"] = outcome(s["expected"], c["verdict"], broken_check=(k == "broken_check"))
        if cells["haunted"].get("expected_transfers") is False and cells["haunted"]["outcome"] != "abstain":
            # the -m32 rebuild's shape differs from the registry compilation: its expected verdict does not apply
            cells["haunted"]["outcome"] = "no_expected"
        if "spectector_upstream_paper_policy" in cells and s.get("published"):
            cells["spectector_upstream_paper_policy"]["vs_published"] = outcome(
                s["published"], cells["spectector_upstream_paper_policy"]["verdict"])
            cells["spectector_upstream"]["vs_published"] = outcome(s["published"], cells["spectector_upstream"]["verdict"])
        preds = {}
        for k, p in (s.get("predicted") or {}).items():
            c = cells.get(k, {})
            got = c.get("verdict")
            txt = str(p).lower()
            head = txt.split()[0].strip("(:;,")
            norm = {"model_leak": "leak"}.get(head, head)
            gotn = "leak" if got in LEAKY else got
            if norm in ("cannot", "no") or (got in ("out_of_model", None) and not c.get("raw_verdict")):
                st = "n/a"
            elif got == "not_run":
                st = "untested"
            elif k == "invisispec" and "attacker" in c.get("why", ""):
                st = "untested (attacker does not fire in gem5)"
            elif k == "emulator" and c.get("raw_verdict"):
                st = "untestable (no symbol layout)"
            elif head in ("undetermined", "unclear"):
                st = f"resolved: {got}"
            elif "must map to abstain" in txt and got in DECLINE:
                st = "confirmed (mapped to abstain as required)"
            elif k.startswith("spectector") and "does not assemble" in c.get("why", ""):
                st = "superseded (translation layer's assembler check)"
            elif k.startswith("spectector") and (c.get("rewritten") or c.get("lost")):
                st = "superseded (translation layer " + ("refused it" if c.get("lost") else "rewrote it") + ")"
            elif norm == gotn:
                st = "confirmed"
            else:
                st = "refuted"
            preds[k] = {"predicted": p, "got": got, "status": st}
        rows.append({**s, "cells": cells, "predictions": preds})
    return rows


def summarise(rows):
    sm = {}
    for v in VERIFIERS + CONTEXT:
        cnt = collections.Counter(r["cells"][v]["outcome"] for r in rows if v in r["cells"])
        by_cls = collections.defaultdict(collections.Counter)
        for r in rows:
            if v in r["cells"]:
                by_cls[r.get("class") or "?"][r["cells"][v]["outcome"]] += 1
        sm[v] = {"total": dict(cnt), "by_class": {k: dict(c) for k, c in sorted(by_cls.items())},
                 "misses": [r["id"] for r in rows if r["cells"].get(v, {}).get("outcome") == "miss"],
                 "false_alarms": [r["id"] for r in rows if r["cells"].get(v, {}).get("outcome") == "false_alarm"]}
    pc = collections.Counter((k, p["status"]) for r in rows for k, p in r["predictions"].items())
    sm["predictions"] = {f"{k}:{st}": n for (k, st), n in sorted(pc.items())}
    sm["predictions_refuted"] = [{"id": r["id"], "verifier": k, **p} for r in rows
                                 for k, p in r["predictions"].items() if p["status"] == "refuted"]
    pub = collections.Counter((r["cells"][v].get("vs_published")) for r in rows for v in
                              ("spectector_upstream", "spectector_upstream_paper_policy")
                              if v in r["cells"] and "vs_published" in r["cells"][v])
    sm["spectector_vs_published"] = {
        v: dict(collections.Counter(r["cells"][v]["vs_published"] for r in rows
                                    if "vs_published" in r["cells"].get(v, {})))
        for v in ("spectector_upstream", "spectector_upstream_paper_policy")}
    del pub
    return sm


def main():
    rows = build()
    (RES / "matrix.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    sm = summarise(rows)
    (RES / "summary.json").write_text(json.dumps(sm, indent=1))
    for v in VERIFIERS + CONTEXT:
        print(f"{v:34} {sm[v]['total']}")
    print(json.dumps(sm["predictions"], indent=0))
    print(json.dumps(sm["spectector_vs_published"]))


if __name__ == "__main__":
    sys.exit(main())
