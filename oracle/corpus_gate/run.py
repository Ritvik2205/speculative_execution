"""Corpus label gate: what our verifiers say about the actual rows of the
training and test sets (ticket "Corpus label gate",
.scratch/label-verification-replan/issues/35-corpus-label-gate.md).

Rows: v54_train, v54_test, v55_train, and the corpus-derived rows of the pairs
graph-model set (those taken from v54 and the x86 benign files). Benign
baseline: the x86 benign windows (v54/data/benign_x86_64_gcc*.jsonl), judged
in the same run by the same wrapper.

Key: sha1 of the row's sequence joined by newlines (the same key as
gen/label_corpus_gate.record_key), so a verdict joins every copy of a row.

One verdict record per (row, verifier):

  spectector_upstream        every row that translates without loss (translation
                             layer, default policy: no public inputs declared,
                             entry at the first instruction)
  spectector_combined_v2     the same rows, -v 2 (SAFE only with endbr)
  spectector_combined_v4     the same rows, -v 4
  harness, revizor,          unrunnable for every corpus row: a row is a window
  emulator_broken            cut from a function, not a program with a victim
                             entry, harness symbols or a Revizor sandbox

Rows that do not translate get `unrunnable` from every Spectector variant with
the translation losses as the reason; never safe.

    python3 -m oracle.corpus_gate.run [--skip-spectector]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from oracle.translate import coverage as cov  # noqa: E402
from oracle.translate.spectector_run import Sample, run_batch  # noqa: E402

OUT = ROOT / "oracle" / "corpus_gate" / "results"
CORPUS = ["v54/data/v54_train.jsonl", "v54/data/v54_test.jsonl", "v55/data/v55_train.jsonl"]
PAIRS = "eval/pairs/data/v2/gine_train_labels.jsonl"
BENIGN = ["v54/data/benign_x86_64_gcc.jsonl", "v54/data/benign_x86_64_gcc_O0_hoff.jsonl"]

# Mechanism class for claims ("Which vulnerability classes this effort pursues").
MECHANISM = {"SPECTRE_V1": "PHT", "SPECTRE_V4": "PHT (labelled V4)", "SPECTRE_V2": "branch target injection",
             "SPECTRE_RSB": "return misprediction", "L1TF": "L1TF",
             "MDS": "assist forwarding (MDS or LVI-Null), mechanism unconfirmed",
             "RETBLEED": "unverified class (RETBLEED)", "BRANCH_HISTORY_INJECTION": "unverified class (BHI)",
             "INCEPTION": "unverified class (INCEPTION)", "BENIGN": "benign"}
NOT_A_PROGRAM = ("a corpus row is a window cut from a function: no victim entry, no harness "
                 "symbols, no Revizor sandbox, so it cannot be wrapped")


def key(seq) -> str:
    return hashlib.sha1("\n".join(seq).encode()).hexdigest()


def load_rows():
    """Unique rows by key, each with every (set, index, label) it appears under."""
    rows = {}

    def add(set_name, k, r, label):
        kk = key(r["sequence"])
        e = rows.setdefault(kk, {"key": kk, "sequence": r["sequence"], "arch": r.get("arch"),
                                 "appearances": []})
        e["appearances"].append({"set": set_name, "index": k, "label": label})

    for p in CORPUS:
        for k, line in enumerate(open(ROOT / p)):
            r = json.loads(line)
            add(Path(p).stem, k, r, r.get("label"))
    for k, line in enumerate(open(ROOT / PAIRS)):
        r = json.loads(line)
        if r.get("src") in CORPUS[:2] + BENIGN:
            add("pairs_gine", k, r, r.get("class9") or r.get("label"))
    for p in BENIGN:
        for k, line in enumerate(open(ROOT / p)):
            r = json.loads(line)
            add("benign_x86", k, r, "BENIGN")
    for e in rows.values():
        labels = collections.Counter(a["label"] for a in e["appearances"]
                                     if a["set"] != "pairs_gine")
        e["label"] = labels.most_common(1)[0][0] if labels else e["appearances"][0]["label"]
        e["label_conflict"] = len(labels) > 1
        e["mechanism"] = MECHANISM.get(e["label"], e["label"])
    return rows


def translate(rows):
    """Translation status per x86 row, then Spectector's own parser on the lossless ones."""
    lossless = {}
    for e in rows.values():
        if e["arch"] != "x86_64":
            e["translation"] = {"status": "no verifier for this ISA"}
            continue
        seq, text = e["sequence"], "\n".join(e["sequence"])
        pre = []
        if any(cov._OBJDUMP_TARGET.search(s) for s in seq):
            pre.append("branch target is an objdump address annotation")
        if cov._PLACEHOLDER.search(text):
            pre.append("name neutralised to a placeholder (e.g. <fn>)")
        defined = {m.group(1) for s in seq if (m := cov._LABEL_DEF.match(s))}
        if any((m := cov._BRANCH.match(s.replace("\t", " "))) and m.group(2) not in defined for s in seq):
            pre.append("branch target outside the window")
        r, norm = cov._record("corpus_gate", e["key"], text, pre_loss=pre or None)
        e["translation"] = {"status": r["status"], "losses": r.get("losses", [])}
        if norm is not None:
            lossless[e["key"]] = norm
    parsed = cov.parse_pass(list(lossless.items()), batch="corpus_gate_parse")
    for k, p in parsed.items():
        e = rows[k]
        if p["unsupported"] or p["unknown_pc"]:
            e["translation"] = {"status": "lossy", "losses":
                                [f"Spectector parser: unsupported {u}" for u in p["unsupported"]]
                                + [f"Spectector parser: undeclared label {u}" for u in p["unknown_pc"]]}
            lossless.pop(k)
        else:
            e["translation"]["status"] = "lossless_parsed"
    return lossless


RUNS = {"spectector_upstream": None, "spectector_combined_v2": "2", "spectector_combined_v4": "4"}


def run_spectector(lossless, timeout):
    out = {}
    for name, v in RUNS.items():
        samples = [Sample(f"g{k[:12]}", text, None, None, None) for k, text in lossless.items()]
        back = {f"g{k[:12]}": k for k in lossless}
        res = run_batch(samples, versions=v, timeout=timeout, batch=f"corpus_gate_{name}")
        out[name] = {back[r.sample_id]: r for r in res}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-spectector", action="store_true")
    ap.add_argument("--timeout", type=int, default=300)
    a = ap.parse_args(argv)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    lossless = translate(rows)
    print(f"{len(rows)} unique rows, {len(lossless)} translate without loss", flush=True)
    spec = {} if a.skip_spectector else run_spectector(lossless, a.timeout)
    with open(OUT / "rows.jsonl", "w") as fr, open(OUT / "verdicts.jsonl", "w") as fv:
        for e in rows.values():
            fr.write(json.dumps({k: e[k] for k in ("key", "arch", "label", "label_conflict", "mechanism",
                                                    "appearances", "translation")}) + "\n")
            for name in RUNS:
                if e["key"] in spec.get(name, {}):
                    r = spec[name][e["key"]]
                    rec = {"verdict": r.verdict, "reasons": r.reasons, "verifier_version": r.verifier_version}
                elif e["arch"] != "x86_64":
                    rec = {"verdict": "unrunnable", "reasons": ["no Spectector path for this ISA"]}
                elif e["translation"]["status"] != "lossless_parsed":
                    rec = {"verdict": "unrunnable", "reasons": e["translation"]["losses"]}
                else:
                    rec = {"verdict": "not run", "reasons": []}
                fv.write(json.dumps({"key": e["key"], "verifier": name, **rec}) + "\n")
            for name in ("harness", "revizor", "emulator_broken"):
                fv.write(json.dumps({"key": e["key"], "verifier": name, "verdict": "unrunnable",
                                     "reasons": [NOT_A_PROGRAM]}) + "\n")
    print("wrote", OUT / "rows.jsonl", OUT / "verdicts.jsonl", flush=True)


if __name__ == "__main__":
    main()
