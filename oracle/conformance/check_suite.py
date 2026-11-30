#!/usr/bin/env python3
"""Static checks for the verifier conformance suite.

Checks that the manifest and the sample files agree, that every sample
assembles with llvm-mc (or is rejected, for the samples that are meant to be
invalid), and that each file keeps the shape the verifiers need:
`victim` is the first instruction (upstream Spectector starts at pc 0) and
there are no numeric local labels (Spectector's GAS parser does not read them).

This runs no verifier. Verdicts come from the blind-spot matrix run.

    python3 oracle/conformance/check_suite.py            # exit 0 when all pass
    python3 oracle/conformance/check_suite.py --functional   # also run each sample once, natively or under Rosetta

The functional run only shows that a sample executes in-bounds calls and
returns. It says nothing about speculation.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = {"leak", "safe", "broken", "unrunnable", "undetermined"}
BASIS = {"measured", "architecture", "reasoned", "open"}
REQUIRED = ("id", "file", "class", "probe", "expected", "expected_basis",
            "justification", "harness_driver", "assembles", "predicted")
# symbols a sample may reference without defining them
HARNESS_SYMBOLS = ("array1_size", "array1", "array2", "temp", "ptr_slow", "slot",
                   "ext_lfence", "ext_ret")
SAMPLE_GLOBALS = ("victim", "fnptr", "leaky", "benign_target")


def find_llvm_mc() -> str | None:
    for cand in (os.environ.get("LLVM_MC"), shutil.which("llvm-mc"),
                 "/opt/homebrew/opt/llvm/bin/llvm-mc", "/usr/local/opt/llvm/bin/llvm-mc"):
        if cand and os.path.exists(cand):
            return cand
    return None


def assembles(llvm_mc: str, path: str) -> tuple[bool, str]:
    r = subprocess.run([llvm_mc, "-triple=x86_64-linux-gnu", "-filetype=obj", "-o", os.devnull, path],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stderr.strip()


def shape_errors(text: str) -> list[str]:
    errs = []
    code = [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    body = [l for l in code if not l.strip().startswith((".text", ".globl"))]
    if not body or body[0].strip() != "victim:":
        errs.append("victim: is not the first label in the file")
    if re.search(r"^\s*\d+:", text, re.M) or re.search(r"\b\d+[fb]\b", text):
        errs.append("numeric local label")
    if "/*" in text:
        errs.append("C-style comment (Spectector's GAS parser only reads # comments)")
    return errs


def functional(sample_paths: list[tuple[dict, str]]) -> list[str]:
    """Build each runnable sample with a tiny driver and call victim() in bounds."""
    errs = []
    mac = platform.system() == "Darwin"
    if not mac and platform.machine() not in ("x86_64", "AMD64"):
        return ["functional run needs x86-64 Linux or macOS with Rosetta"]
    cc = ["cc", "-arch", "x86_64"] if mac else ["cc"]
    names = "|".join(HARNESS_SYMBOLS + SAMPLE_GLOBALS)

    def port(src: str) -> str:
        # Mach-O prefixes C symbols with an underscore.
        return re.sub(rf"(?<![\w.])({names})(?!\w)", r"_\1", src) if mac else src

    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(HERE, "support", "ext_stubs.s")) as f:
            stubs = os.path.join(tmp, "ext_stubs.s")
            open(stubs, "w").write(port(f.read()))
        driver = os.path.join(HERE, "support", "functional_driver.c")
        for entry, path in sample_paths:
            src = os.path.join(tmp, os.path.basename(path))
            open(src, "w").write(port(open(path).read()))
            exe = os.path.join(tmp, entry["id"])
            defs = ["-DDEFINE_FNPTR"] if "fnptr" not in open(path).read() else []
            b = subprocess.run(cc + ["-O1", "-w", "-o", exe, driver, src, stubs] + defs,
                               capture_output=True, text=True)
            if b.returncode != 0:
                errs.append(f"{entry['id']}: build failed: {b.stderr.strip()[:300]}")
                continue
            try:
                r = subprocess.run([exe], capture_output=True, text=True, timeout=60)
            except subprocess.TimeoutExpired:
                errs.append(f"{entry['id']}: functional run timed out")
                continue
            if r.returncode != 0:
                errs.append(f"{entry['id']}: functional run exit {r.returncode}: {r.stdout.strip()[:200]}")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--functional", action="store_true")
    args = ap.parse_args()

    manifest = json.load(open(os.path.join(HERE, "manifest.json")))
    samples = manifest["samples"]
    errs: list[str] = []
    llvm_mc = find_llvm_mc()
    if llvm_mc is None:
        errs.append("llvm-mc not found (set LLVM_MC)")

    ids = [s.get("id") for s in samples]
    if len(ids) != len(set(ids)):
        errs.append("duplicate ids in manifest")
    listed = {s["file"] for s in samples}
    on_disk = {"samples/" + f for f in os.listdir(os.path.join(HERE, "samples")) if f.endswith(".s")}
    for f in sorted(on_disk - listed):
        errs.append(f"{f}: on disk but not in the manifest")

    runnable = []
    for s in samples:
        sid = s.get("id", "?")
        for k in REQUIRED:
            if k not in s:
                errs.append(f"{sid}: missing field {k}")
        if s.get("expected") not in EXPECTED:
            errs.append(f"{sid}: expected={s.get('expected')!r}")
        if s.get("expected_basis") not in BASIS:
            errs.append(f"{sid}: expected_basis={s.get('expected_basis')!r}")
        if (s.get("expected") == "undetermined") != (s.get("expected_basis") == "open"):
            errs.append(f"{sid}: 'undetermined' and basis 'open' go together")
        if (s.get("expected") == "unrunnable") != (s.get("assembles") is False):
            errs.append(f"{sid}: expected 'unrunnable' and assembles=false go together")
        path = os.path.join(HERE, s["file"])
        if not os.path.exists(path):
            errs.append(f"{sid}: {s['file']} missing")
            continue
        text = open(path).read()
        errs += [f"{sid}: {e}" for e in shape_errors(text)]
        if llvm_mc:
            ok, msg = assembles(llvm_mc, path)
            if ok != s["assembles"]:
                errs.append(f"{sid}: assembles={ok}, manifest says {s['assembles']} {msg[:200]}")
        if s["assembles"]:
            runnable.append((s, path))

    if args.functional and not errs:
        errs += functional(runnable)

    for e in errs:
        print("FAIL", e)
    print(f"{len(samples)} samples, {len(errs)} problems"
          + (", functional run included" if args.functional else ""))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
