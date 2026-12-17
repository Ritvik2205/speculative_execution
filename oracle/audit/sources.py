"""Turn each tool's stored output into the seven verdicts, keyed by program.

Key: sha1 of the program's instruction sequence joined by newlines, as it
appears on a side of a labelled pair (the same key as the corpus gate). Every
loader returns {key: VerdictRecord}. Nothing here applies the agreement rules.

Mappings (ticket "Verdict mapping onto the leak definition", prereg amendments
2026-12-08 second to fifth):

  revizor      10 replays (3 recorded label runs + 7 top-up runs). all violate
               -> model_leak; none -> safe only if every top-up boot had a
               same-class positive (some program violating in that boot),
               else abstain; any split -> flaky; any error -> unrunnable;
               input classes below 90% of the original's -> unrunnable
               (ticket 25); fewer than 10 -> missing (uncovered).
  spectector   oracle/translate judge (rules J1-J3): leak -> model_leak.
  harness      the harness's own verdicts (oracle/harness/verdicts.py) are
               already in the seven; passed through.
  broken_check Revizor programs are not broken by construction (CT-SEQ,
               ticket "Architectural-leak check"); others need a run.
"""
from __future__ import annotations

import collections
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

from oracle.audit.rules import (ABSTAIN, BROKEN, FLAKY, LEAK, MODEL_LEAK, SAFE, UNRUNNABLE,
                                VERDICTS)

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class VerdictRecord:
    verifier: str
    verdict: str
    reasons: list[str] = field(default_factory=list)
    verifier_version: str = ""
    meta: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.verdict not in VERDICTS:
            raise ValueError(f"{self.verifier}: {self.verdict!r} is not one of the seven verdicts")


def key(seq) -> str:
    if isinstance(seq, str):
        seq = eval(seq) if seq.startswith("[") else seq.split("\n")   # pairs files store lists, some as repr
    return hashlib.sha1("\n".join(seq).encode()).hexdigest()


# --------------------------------------------------------------------------- pairs
def load_pairs(files: list[str], cls: str = "SPECTRE_V1") -> list[dict]:
    out = []
    for f in files:
        for line in open(ROOT / f):
            r = json.loads(line)
            if r["cls"] != cls:
                continue
            out.append({"pair_id": r["pair_id"], "file": Path(f).name, "set": r["set"],
                        "kind": r["kind"], "label_source": r.get("label_source"),
                        "base": r["base"], "leak_key": key(r["leak"]), "safe_key": key(r["safe"]),
                        "leak_seq": r["leak"], "safe_seq": r["safe"]})
    return out


# --------------------------------------------------------------------------- revizor
def _input_class_floor(input_class_json: Path) -> dict:
    """(group, variant) -> minimum effective classes of the group's original, from ticket 25."""
    if not input_class_json.exists():
        return {}
    rows = json.load(open(input_class_json))["rows"]
    orig = collections.defaultdict(list)
    for r in rows:
        if r["vtype"] == "original" and r.get("eff") is not None:
            orig[r["group"]].append(r["eff"])
    return {g: min(v) for g, v in orig.items()}


def revizor_cells(topup_local: Path, input_class_json: Path,
                  unrunnable_labels: Path, phases=("a", "b", "c"), recorded: int = 3,
                  arm: str | None = None) -> dict[tuple[str, str], VerdictRecord]:
    """10-replay Revizor verdicts per (violation group suffix, variant), over the
    top-up phases a, b (pair programs) and c (control programs).

    The defaults are the V1 top-up (3 recorded label runs + 7 new). Other runs of
    the same kind: the non-PHT top-up (phases ("s", "c")); the flake re-run
    (phases ("",): the root itself, recorded=0, arm="smt_on": its own 10 SMT-on
    replays are the 10). `arm` keeps only runs of that arm."""
    floor = _input_class_floor(input_class_json)
    unrun25 = set()
    if unrunnable_labels.exists():
        for line in open(unrunnable_labels):
            r = json.loads(line)
            unrun25.add((r["group"], r["variant"]))
    out = {}
    for phase in phases:
        d = topup_local / phase if phase else topup_local
        if not (d / "plan.jsonl").exists():
            continue
        plan = {c["cell"]: c for c in map(json.loads, open(d / "plan.jsonl"))}
        runs = collections.defaultdict(list)
        if (d / "runs.jsonl").exists():
            for r in map(json.loads, open(d / "runs.jsonl")):
                if arm is None or r.get("arm") == arm:
                    runs[r["cell"]].append(r)
        boots = {}
        if (d / "env.jsonl").exists():
            for e in map(json.loads, open(d / "env.jsonl")):
                boots[(e.get("arm"), e["rep"])] = e["boot"]

        def boot(r):
            return boots.get((r.get("arm"), r["rep"]))
        # same-boot positive: per boot, did any program of the class violate?
        positive_boot = collections.defaultdict(bool)
        for cell, rs in runs.items():
            for r in rs:
                if r["outcome"] == "violation":
                    positive_boot[(plan[cell]["cls"], boot(r))] = True
        for cell, c in plan.items():
            new = sorted(runs.get(cell, []), key=lambda r: r["rep"])
            prior = list(c["prior_runs"][:recorded]) if recorded else []
            outcomes = prior + [r["outcome"] for r in new]
            meta = {"phase": phase or topup_local.name, "group": c["group"], "variant": c["variant"],
                    "cls": c["cls"], "asm_sha256": c.get("asm_sha256"),
                    "prior_runs": prior, "new_runs": [r["outcome"] for r in new],
                    "boots": sorted({str(boot(r)) for r in new})}
            if len(outcomes) < 10:
                continue                                    # not complete: uncovered
            n = sum(o == "violation" for o in outcomes)
            if any(o == "error" for o in outcomes):
                v, why = UNRUNNABLE, ["a replay ended in error"]
            elif 0 < n < 10:
                v, why = FLAKY, [f"{n} of 10 replays violated"]
                meta["split"] = n
            elif n == 10:
                v, why = MODEL_LEAK, ["10 of 10 replays violated"]
            else:
                effs = [r.get("effective_cls") for r in new if r.get("effective_cls") is not None]
                orig = floor.get(c["group"])
                if (c["group"], c["variant"]) in unrun25 or (effs and orig and min(effs) < 0.9 * orig):
                    v, why = UNRUNNABLE, ["input classes below 90% of the original's (ticket 25)"]
                elif all(positive_boot[(c["cls"], boot(r))] for r in new):
                    v, why = SAFE, ["0 of 10 replays violated; same-class violation in every top-up boot"]
                else:
                    v, why = ABSTAIN, ["0 of 10 replays violated; no same-boot positive"]
            out[(c["group"].split("_")[-1], c["variant"])] = VerdictRecord("revizor", v, why, "revizor@df67198", meta)
    return out


def revizor_topup(topup_local: Path, pairs: list[dict], input_class_json: Path,
                  unrunnable_labels: Path) -> dict[str, VerdictRecord]:
    """10-replay Revizor verdicts for the pair sides, keyed by program."""
    cells = revizor_cells(topup_local, input_class_json, unrunnable_labels)
    out = {}
    for p in pairs:
        if p["label_source"] != "hardware":
            continue
        g = p["base"].split("::")[1]
        for side, v in zip(("leak", "safe"), p["kind"].split("|")):
            if (g, v) in cells:
                out[p[f"{side}_key"]] = cells[(g, v)]
    return out


# --------------------------------------------------------------------------- spectector
def spectector_results(path: Path, verifier: str = "spectector") -> dict[str, VerdictRecord]:
    """JSONL of {key, verdict, reasons, verifier_version} from oracle/translate (judge J1-J3)."""
    out = {}
    if not path.exists():
        return out
    for r in map(json.loads, open(path)):
        v = {"leak": MODEL_LEAK}.get(r["verdict"], r["verdict"])
        out[r["key"]] = VerdictRecord(verifier, v, r.get("reasons", []), r.get("verifier_version", ""),
                                      {k: r[k] for k in r if k not in ("key", "verdict", "reasons",
                                                                         "verifier_version")})
    return out


# --------------------------------------------------------------------------- harness
def harness_results(path: Path) -> dict[str, VerdictRecord]:
    out = {}
    if not path.exists():
        return out
    for r in map(json.loads, open(path)):
        out[r["key"]] = VerdictRecord("harness", r["verdict"], r.get("reasons", []),
                                      r.get("verifier_version", ""), r.get("meta", {}))
    return out


# --------------------------------------------------------------------------- broken check
def broken_check(pairs: list[dict], emulator: Path | None = None) -> dict[str, VerdictRecord]:
    out = {}
    for p in pairs:
        if p["label_source"] == "hardware":
            for side in ("leak", "safe"):
                out[p[f"{side}_key"]] = VerdictRecord(
                    "broken_check", SAFE, ["Revizor CT-SEQ program: not broken by construction"])
    if emulator and emulator.exists():
        for r in map(json.loads, open(emulator)):
            out[r["key"]] = VerdictRecord("broken_check", BROKEN if r["broken"] else SAFE,
                                          r.get("reasons", []), r.get("verifier_version", ""))
    return out


__all__ = ["VerdictRecord", "key", "load_pairs", "revizor_topup", "spectector_results",
           "harness_results", "broken_check", "LEAK"]
