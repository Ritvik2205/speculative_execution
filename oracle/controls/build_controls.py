#!/usr/bin/env python3
"""Build oracle/controls/controls.json: the registry of positive and negative controls.

A control is a sample whose leak or safe status is known independently of the
verifier under test (GLOSSARY.md). The registry records, per control, where it
lives, its expected verdict under the primary leak definition, how that is
known, and which verifiers can be given it. It holds no third-party file
content: third-party controls are referenced by path, pinned commit and sha256,
and fetched by fetch_third_party.sh into a gitignored directory.

    bash oracle/controls/fetch_third_party.sh
    python3 oracle/controls/build_controls.py [--archive ~/specexec-archive/i5]

Nothing here runs a verifier or any third-party code.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
TP = os.path.join(HERE, "third_party")

BASIS = {
    "measured": "secret recovery (or its absence next to a positive control) measured on the i5 proof-of-concept harness",
    "architecture": "follows from documented instruction semantics",
    "literature": "published as a working attack, not yet reproduced by us",
    "reasoned": "argued from the mechanism",
    "hardware_model_leak": "Revizor violation in 3 of 3 runs on the i5: evidence of a leak, not a recovered secret",
    "measured_absent": "no Revizor violation in the same boot in which the unfenced twin violated",
    "single_verifier": "one verifier's model leak only",
}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_head(path: str) -> str:
    return subprocess.run(["git", "-C", path, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


# --------------------------------------------------------------------------- own controls
# Conformance-suite samples that qualify as controls. The other suite samples are probes:
# their expected verdicts are predictions and must not be used to accept or reject a verifier.
OWN = {
    "F-1": ("positive", ["harness_positive:SPECTRE_V1", "spectector", "error_correlation"]),
    "V4-1": ("positive", ["harness_positive:STORE_BYPASS", "error_correlation"]),
    "F-2": ("negative", ["invisispec_lfence_control", "spectector", "error_correlation"]),
    "V4-2": ("negative", ["error_correlation"]),
    "D-3": ("negative", ["spectector", "error_correlation"]),
    "P-2": ("negative", ["spectector", "error_correlation"]),
    "F-6": ("negative", ["spectector", "error_correlation"]),
    "W-1": ("negative", ["error_correlation"]),
    "W-2": ("negative", ["spectector", "error_correlation"]),
    "R-3": ("negative", ["error_correlation"]),
    "BR-1": ("broken", ["broken_check"]),
}


def own_controls() -> list[dict]:
    man = json.load(open(os.path.join(REPO, "oracle", "conformance", "manifest.json")))["samples"]
    by_id = {s["id"]: s for s in man}
    out = []
    for cid, (role, purposes) in OWN.items():
        s = by_id[cid]
        path = os.path.join("oracle", "conformance", s["file"])
        out.append({
            "id": f"own/{cid}", "role": role, "class": s["class"], "source": "own (conformance suite)",
            "location": {"kind": "repo", "path": path, "sha256": sha256(os.path.join(REPO, path))},
            "expected": s["expected"], "expected_basis": s["expected_basis"], "reason": s["justification"],
            "formats": ["harness:" + s["harness_driver"], "gas"], "purposes": purposes,
        })
    return out


# --------------------------------------------------------------------------- Kocher's 15 examples
# How each example fits the harness's V1 driver (victim(x), train in bounds, flush array1_size).
KOCHER_FIT = {
    "01": "direct", "02": "direct", "03": "direct", "13": "direct",
    "11ker": "direct (transmitting load is inside mymemcmp; temp is an int)",
    "04": "adapter: index is x << 1, the attack index must be halved",
    "05": "adapter: reads array1[x-1] downwards in a loop with an int counter; attack index offset by one, secret within 2 GiB",
    "08": "adapter: index is x + 1",
    "14": "adapter: index is x ^ 255",
    "12": "adapter: two arguments (x + y)",
    "15": "adapter: argument is a pointer to x",
    "06": "adapter: the bound is array_size_mask, which must be flushed instead of array1_size",
    "09": "adapter: second argument is a pointer to a flag, which must be flushed",
    "07": "different attacker: gate is x == last_x (static state), not a bounds check",
    "10": "different attacker: leaks whether array1[x] == k through one fixed line; needs 256 guesses of k",
}
JCC = re.compile(r"^\s*j(?!mp)[a-z]+\s", re.M)
CMOV = re.compile(r"^\s*cmov[a-z]+\s", re.M)
LFENCE = re.compile(r"^\s*lfence\b", re.M)
ANOMALIES: list[str] = []


def kocher_controls() -> list[dict]:
    root = os.path.join(TP, "spectector-benchmarks")
    if not os.path.isdir(root):
        sys.exit("third_party/spectector-benchmarks missing: run fetch_third_party.sh")
    pin = git_head(root)
    out = []
    for compiler, modes in (("clang", ("any", "lfence", "slh")), ("intel", ("any", "lfence"))):
        for ex, fit in KOCHER_FIT.items():
            for mode in modes:
                for opt in ("o0", "o2"):
                    rel = f"target/{compiler}/{ex}/{mode}.{opt}.s"
                    path = os.path.join(root, rel)
                    text = open(path, errors="replace").read()
                    facts = {"conditional_branches": len(JCC.findall(text)), "cmov": len(CMOV.findall(text)),
                             "lfence": len(LFENCE.findall(text))}
                    n = ex[:2]
                    e = {
                        "id": f"kocher/{compiler}/{ex}/{mode}.{opt}", "class": "SPECTRE_V1",
                        "source": "Kocher's Spectre V1 examples as compiled for the Spectector paper (third party)",
                        "location": {"kind": "third_party", "repo": "spectector/spectector-benchmarks", "commit": pin,
                                     "path": rel, "sha256": sha256(path),
                                     "c_source": f"sources/compiler-countermeasures/{ex}.c",
                                     "spectector_config": f"target/{compiler}/{ex}/config"},
                        "facts": facts, "harness_fit": fit, "formats": ["gas", "c"],
                    }
                    branch_free = not facts["conditional_branches"]
                    if branch_free and not facts["cmov"]:
                        ANOMALIES.append(f"{rel}: no conditional branch and no cmov")
                    if mode in ("any", "lfence") and branch_free:
                        if n != "08" or opt != "o2":
                            ANOMALIES.append(f"{rel}: branch-free outside example 8 at -O2")
                        e.update(role="negative", expected="safe", expected_basis="reasoned",
                                 reason="Compiled to a conditional move with no conditional branch, so there is no branch to mispredict; the index is architecturally in bounds on every execution."
                                        + (" Carries no lfence although it is the 'fenced' build: there is no branch to fence." if mode == "lfence" and not facts["lfence"] else ""),
                                 published={"spectector_paper": "safe"},
                                 purposes=["spectector", "error_correlation"])
                    elif mode == "any":
                        if facts["lfence"]:
                            ANOMALIES.append(f"{rel}: unprotected build contains lfence")
                        e.update(role="positive", expected="leak", expected_basis="literature",
                                 reason="Kocher presents each example as a variant of the Spectre V1 bounds-check bypass; this compilation keeps a conditional branch and has no fence. Not yet recovered on the i5 by our harness.",
                                 published={"spectector_paper": "leak"})
                        e["purposes"] = ["spectector", "error_correlation"] + (
                            ["harness"] if not fit.startswith("different") else [])
                    elif mode == "lfence":
                        if not facts["lfence"]:
                            ANOMALIES.append(f"{rel}: fenced build has a conditional branch and no lfence")
                        fenced_ok = facts["lfence"] >= facts["conditional_branches"]
                        e.update(role="negative" if fenced_ok else "reproduction",
                                 expected="safe" if fenced_ok else None,
                                 expected_basis="reasoned" if fenced_ok else None,
                                 reason="Compiled with automatic speculation barriers (Clang: after each branch; ICC: -mconditional-branch=all-fix). Fence coverage of every path is the compiler's claim plus the paper's analysis; we have only counted that there are at least as many lfence as conditional branches."
                                        if fenced_ok else
                                        "Fenced build with fewer lfence than conditional branches; coverage not established, so it is kept only to reproduce the published Spectector result.",
                                 published={"spectector_paper": "safe"},
                                 purposes=["spectector", "invisispec_lfence_control", "error_correlation"] if fenced_ok else ["spectector_reproduction"])
                    else:  # slh
                        flagged = (n, opt) in (("10", "o2"), ("15", "o0"))
                        e.update(role="reproduction", expected=None, expected_basis=None,
                                 reason="Speculative load hardening. Used only to check that our Spectector reproduces its published result; not a negative control, because the paper itself reports leaks in two of these files.",
                                 published={"spectector_paper": "leak" if flagged else "safe"},
                                 purposes=["spectector_reproduction"])
                    out.append(e)
    return out


# Recorded by oracle/controls/run_spectector_selftest.sh on 2026-11-30 (Docker, linux/amd64
# emulated on an Apple-silicon Mac, Z3 4.8.4). Re-run the script to refresh.
SELFTEST_RUN = {
    "date": "2026-11-30",
    "image": "ghcr.io/ritvik2205/specdiscover-spectector@sha256:68fcf2433080958a334473bad2b004a440c6cce0935795ab01404977ab83307e",
    "image_source_matches_commit": True,  # sha256 of every src/*.pl and tests/* equals the clone at the pinned commit
    "runner": "oracle/controls/run_spectector_selftest.sh",
    "output_sha256": "86eb3ede8281910ea1a071fcd0309ef3e30ba9e1342d918bf459dd25c1234a80",
    "output_lines": 1409, "expected_lines": 1406, "diff_lines": 3,
    "byte_identical": False,
    "verdict_lines_match": True,
    "difference": "The one non-interference case prints three extra status lines ('[Found data leak]', '[No control leak]', '[path is unsafe]') before '[program is unsafe]'. The source at the pinned commit prints them (src/spectector_noninter.pl); the shipped expected-output file does not contain them. Everything else is identical, and the difference repeats on every run.",
}


def spectector_selftest() -> list[dict]:
    root = os.path.join(TP, "spectector")
    ok = os.path.join(root, "tests", "test_results.txt-ok")
    return [{
        "id": "spectector/tests", "role": "reproduction", "class": None,
        "source": "Spectector's own regression tests (third party)",
        "location": {"kind": "third_party", "repo": "spectector/spectector", "commit": git_head(root),
                     "path": "tests/runtests.sh", "expected_output": "tests/test_results.txt-ok",
                     "expected_output_sha256": sha256(ok)},
        "expected": None, "expected_basis": None,
        "reason": "Installation check: the script's output is compared with the expected-output file shipped next to it. It exercises the engine on micro-assembly programs; only one case is a speculative non-interference check (the Fig. 10 program at window 4, expected 'program is unsafe').",
        "measured": SELFTEST_RUN,
        "formats": ["muasm"], "purposes": ["spectector_reproduction"],
    }]


# --------------------------------------------------------------------------- Revizor hardware seeds
def revizor_controls(archive: str | None, per_class: int = 3) -> tuple[list[dict], dict]:
    runs = collections.defaultdict(lambda: collections.defaultdict(list))
    cls_of = {}
    for line in open(os.path.join(REPO, "oracle", "revizor", "results", "hw_label_261007", "runs.jsonl")):
        r = json.loads(line)
        runs[r["group"]][r["variant"]].append(r["outcome"])
        cls_of[r["group"]] = r["cls"]
    sums = {}
    if archive and os.path.exists(os.path.join(archive, "SHA256SUMS.i5")):
        for line in open(os.path.join(archive, "SHA256SUMS.i5")):
            h, p = line.rstrip("\n").split("  ", 1)
            if p.startswith("rvzr_hwlabel/") and p.endswith("/program.asm"):
                sums[p] = h
    eligible = collections.defaultdict(list)
    for g, v in runs.items():
        if v["original"] == ["violation"] * 3 and v["fence_all"] == ["none"] * 3:
            eligible[cls_of[g]].append(g)
    out = []
    for cls in sorted(eligible):
        for g in sorted(eligible[cls])[:per_class]:
            vid = g.split("_")[-1]
            base = f"rvzr_hwlabel/{cls.lower()}/{vid}"
            for variant, role, expected in (("original", "positive", "leak"), ("fence_all", "negative", "safe")):
                rel = f"{base}/{variant}/program.asm"
                e = {
                    "id": f"revizor/{cls}/{vid}/{variant}", "role": role, "class": cls,
                    "source": "Revizor program found on the i5-8300H, labelled 2026-10-07 (ours)",
                    "location": {"kind": "archive", "root": "~/specexec-archive/i5", "path": rel,
                                 "sha256": sums.get(rel)},
                    "expected": expected,
                    "formats": ["revizor"], "mechanism": "unconfirmed",
                }
                if role == "positive":
                    e.update(expected_basis="hardware_model_leak",
                             reason="Violation in 3 of 3 reproduce runs; its fully fenced version showed none in 3 of 3. Known only through Revizor, so it is a control for Revizor's own repeatability in a boot window and for other verifiers, not for Revizor's correctness.",
                             purposes=["revizor_same_boot_positive:" + cls, "harness_via_adapter"])
                else:
                    e.update(expected_basis="reasoned",
                             reason="Every instruction fenced. Weak as a control for Revizor itself: its observation filter already keeps only programs whose fully fenced version behaves differently.",
                             purposes=["harness_via_adapter"])
                out.append(e)
    return out, {c: len(v) for c, v in eligible.items()}


def revizor_upstream() -> list[dict]:
    out = []
    for name, cls, cond in (
        ("spectre_v2", "SPECTRE_V2", "only with spectre_v2=off retbleed=off and SMT off; no leak under default mitigations"),
        ("spectre_ret", "SPECTRE_RSB", "in both boot configurations"),
    ):
        for variant, role, expected in (("orig", "positive", "leak"), ("fenced", "negative", "safe")):
            out.append({
                "id": f"revizor_upstream/{name}/{variant}", "role": role, "class": cls,
                "source": "Revizor's acceptance test program (third party), fenced twin made by a one-line sed",
                "location": {"kind": "i5", "path": f"~/sca-fuzzer/tests/x86_tests/asm/{name}.asm",
                             "commit": "unrecorded (ticket 'Pin verifier versions')",
                             "fenced_by": ".scratch/label-verification-replan/assets/31-v2-samplesize.sh"},
                "expected": expected, "expected_basis": "hardware_model_leak" if role == "positive" else "measured_absent",
                "reason": (f"Clean single-set trace following the input at 4 of 4 seeds, {cond} "
                           "(tickets 'V2 and return-misprediction hardware smoke test' and 'V2 rerun with IBRS off and SMT off')."
                           if role == "positive" else
                           "The same program with one lfence showed no violation at 4 of 4 seeds in the boot where the unfenced one leaked."),
                "formats": ["revizor"], "boot_config": cond,
                "purposes": (["revizor_same_boot_positive:" + cls] if role == "positive" else []),
            })
    return out


def v2_generated() -> list[dict]:
    path = os.path.join("gen", "data", "v2_confirmed_leaks.jsonl")
    r = json.loads(open(os.path.join(REPO, path)).readline())
    return [{
        "id": f"generated/{r['gadget_id']}", "role": "candidate", "class": "SPECTRE_V2",
        "source": "generator sample, the one V2 leak Spectector-Combined reported in 1,200 samples (ours)",
        "location": {"kind": "repo", "path": path, "sha256": sha256(os.path.join(REPO, path))},
        "expected": None, "expected_basis": "single_verifier",
        "reason": "Model leak from Spectector-Combined -v 2 only. Not a control until an independent verifier agrees: it cannot test Spectector-Combined (circular), and no hardware run or harness driver has seen it.",
        "formats": ["gas"], "purposes": [],
    }]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", default=os.path.expanduser("~/specexec-archive/i5"))
    args = ap.parse_args()
    rev, eligible = revizor_controls(args.archive)
    controls = (own_controls() + kocher_controls() + spectector_selftest() + rev
                + revizor_upstream() + v2_generated())
    ids = [c["id"] for c in controls]
    assert len(ids) == len(set(ids))
    doc = {"schema": 1, "basis_vocabulary": BASIS,
           "revizor_eligible_groups_per_class": eligible, "anomalies": ANOMALIES, "controls": controls}
    with open(os.path.join(HERE, "controls.json"), "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")

    by = collections.Counter((c["id"].split("/")[0], c["role"]) for c in controls)
    for k in sorted(by):
        print(f"{k[0]:<18}{k[1]:<13}{by[k]}")
    print("basis:", dict(collections.Counter(c["expected_basis"] for c in controls)))
    purposes = collections.Counter(p for c in controls for p in c.get("purposes", []))
    for p in sorted(purposes):
        print(f"  {p:<45}{purposes[p]}")
    print("revizor eligible groups:", eligible)
    print("revizor rows without archive sha256:",
          sum(1 for c in rev if c["location"]["sha256"] is None))
    for a in ANOMALIES:
        print("ANOMALY", a)
    print(len(controls), "entries")
    return 0


if __name__ == "__main__":
    sys.exit(main())
