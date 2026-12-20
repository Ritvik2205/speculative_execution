"""Lift a Revizor program (or minimised core) into the PHT gadget template `pht_v1` (Mac side).

Ticket "Lift Revizor cores into the PHT template" (.scratch/label-verification-replan/issues/60-...);
rules in prereg amendment 2026-12-20 (second), items 4-5, and ticket 58's decisions.

Why this can work where the old adapter failed: in the template the gate (`cmpq sz, %rdi; jae`)
is the mispredicted branch, so the body runs speculatively with the attacker register holding
`arr + x`. A Revizor body needs no branch of its own to mispredict; it only has to read through
that register and make a later access depend on the value read. The template zeroes %r14, so
Revizor's `[r14 + R]` addressing becomes `[R]`, and binding the attacker pointer to one input
register R reproduces "attacker-controlled index into the sandbox".

Steps, all automatic (no hand edits):
  1. drop exactly the lines Revizor tags `# instrumentation` and the `.macro.measurement_*`
     markers (recorded per body);
  2. Intel -> AT&T with llvm-mc; Revizor labels -> `.L` labels; `jmp .test_case_exit` -> a jump to
     the body's own end label;
  3. body rules (prereg item 4): reject calls, returns, indirect jumps, syscalls, rdtsc(p),
     writes to %rsp/%rbp, fences, and anything that names %rsp/%rbp/%r15 or rip-relative memory;
  4. for each Revizor input register R in a fixed order (rax rbx rcx rdx rsi rdi), render
     `render_spec_gate_tainted(body, attacker_reg=R)` and run the planted-pointer lift
     (`oracle/harness/pointer/lift.lift_text`); the first wrappable R wins, every R's outcome is
     recorded.

    python3 -m oracle.harness.pointer.lift_revizor --groups GROUPS.txt --out OUT_DIR
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from gen.synth.spectector_gadgets import render_spec_gate_tainted  # noqa: E402
from oracle.harness.pointer import lift as PL  # noqa: E402
from oracle.translate.asm import intel_to_att  # noqa: E402

VERSION = "revizor-lift@2"
CLANG = "/opt/homebrew/opt/llvm/bin/clang"


def compile_template(c_text: str) -> tuple[str | None, str]:
    """The renderer emits C with the gadget as inline asm; compile it as the hard-negative
    builder does (clang -target x86_64-linux-gnu -O2 -fno-addrsig -S)."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        c, s = Path(d, "g.c"), Path(d, "g.s")
        c.write_text(c_text)
        r = subprocess.run([CLANG, "-target", "x86_64-linux-gnu", "-O2", "-fno-addrsig", "-S", str(c), "-o", str(s)],
                           capture_output=True, text=True)
        if r.returncode:
            return None, r.stderr.strip().splitlines()[0] if r.stderr.strip() else "clang failed"
        return s.read_text(), ""
CANDIDATES = ("rax", "rbx", "rcx", "rdx", "rsi", "rdi")
SEARCH_ROOTS = [ROOT / "oracle/revizor/results/hw_label_261007/spectre_v1",
                Path.home() / "specexec-archive/i5/rvzr_hwlabel_train/spectre_v1"]

_LABEL = re.compile(r"^(\.[\w.]+):(.*)$")
_FORBID = [
    (re.compile(r"^\s*(call|ret|syscall|sysenter|int\b|rdtscp?|cpuid|[lms]fence|hlt|ud2)", re.I), "forbidden instruction"),
    (re.compile(r"^\s*(jmp|call)q?\s+\*", re.I), "indirect jump"),
    (re.compile(r"%(rsp|esp|sp|spl|rbp|ebp|bp|bpl|r15|r15d|r15w|r15b)\b"), "uses %rsp/%rbp/%r15"),
    (re.compile(r"\(%rip\)"), "rip-relative memory"),
    (re.compile(r"^\s*(push|pop|enter|leave)", re.I), "stack instruction"),
]


def find_program(group: str, variant: str = "original") -> Path | None:
    for r in SEARCH_ROOTS:
        p = r / group / variant / "program.asm"
        if p.exists():
            return p
    return None


_SANDBOX_MASK = re.compile(r"^and\s+r(ax|bx|cx|dx|si|di),\s*0b1{13}$|^and\s+r(ax|bx|cx|dx|si|di),\s*0b1{10}000$")
POLICY = "masks"      # "masks": drop only the sandbox masks; "all": drop every line Revizor tags


def strip_instrumentation(text: str, policy: str | None = None) -> tuple[list[str], list[str]]:
    policy = policy or POLICY
    keep, removed = [], []
    for raw in text.splitlines():
        tagged = "# instrumentation" in raw
        if tagged and policy == "masks" and not _SANDBOX_MASK.match(raw.split("#", 1)[0].strip()):
            tagged = False                      # a fault guard (division, bit ops): kept
        if tagged:
            removed.append(raw.split("#", 1)[0].strip())
            continue
        code = raw.split("#", 1)[0].rstrip()
        if not code.strip() or code.strip().startswith((".intel_syntax", ".section", ".function_")):
            continue
        s = code.strip()
        m = _LABEL.match(s)
        if m:
            name, rest = m.group(1), m.group(2).strip()
            if name.startswith(".macro."):
                removed.append(s)
                continue
            if name == ".test_case_exit":       # Revizor's exit stub: the body ends here
                break
            keep.append(f"{name}:")
            if rest:
                keep.append(rest)
            continue
        keep.append(s)
    return keep, removed


def to_body(intel_lines: list[str]) -> tuple[list[str] | None, str]:
    labels = {l[:-1] for l in intel_lines if l.endswith(":")}
    ren = {l: ".L" + l.replace(".", "_").lstrip("_") for l in labels}
    ren[".test_case_exit"] = ".Lbody_end"
    src = []
    for l in intel_lines:
        if l.endswith(":"):
            src.append(f"{ren[l[:-1]]}:")
            continue
        for a, b in ren.items():
            l = re.sub(rf"(?<![\w.]){re.escape(a)}(?![\w.])", b, l)
        src.append(l)
    att, err = intel_to_att("\n".join(src) + "\n.Lbody_end:\n")
    if att is None:
        return None, f"intel->att: {err}"
    body = []
    for l in att.splitlines():
        s = l.split("#", 1)[0].strip()
        if not s or (s.startswith(".") and not s.endswith(":")):
            continue
        body.append(s)
    for s in body:
        if s.endswith(":"):
            continue
        for rx, why in _FORBID:
            if rx.search(s):
                return None, f"body rule: {why}: {s!r}"
    return body, ""


def drop_broken_training(asm: str, res: dict) -> dict:
    """Training inputs whose architectural run depends on the planted value would leak without
    speculation (Revizor bodies often load a word at an in-bounds index that overlaps the planted
    slot). pointer-lift keeps them in train_xs and caps broken_inputs at 6, so recompute over the
    whole training set and drop them. No clean training input left -> abstain."""
    code, err = PL.T.assemble(asm)
    mode = res["mode"]
    v1, v2 = PL.PROBE[mode]
    bad = [xi for xi in res["train_xs"]
           if PL._trace(code, xi, PL.window(mode, v1), PL.T.A1_SIZE, mode)
           != PL._trace(code, xi, PL.window(mode, v2), PL.T.A1_SIZE, mode)]
    train = [xi for xi in res["train_xs"] if xi not in bad]
    res = {**res, "train_xs": train, "train_dropped_broken": bad}
    if not train:
        return {**res, "status": "abstain", "reason": "every training input is broken"}
    return res


def lift_group(group: str, variant: str = "original", policy: str | None = None) -> dict:
    policy = policy or POLICY
    out = {"group": group, "variant": variant, "lift_version": VERSION, "pointer_lift": PL.VERSION,
           "strip_policy": policy}
    p = find_program(group, variant)
    if p is None:
        return {**out, "status": "missing", "reason": "program.asm not found"}
    out["program"] = str(p)
    keep, removed = strip_instrumentation(p.read_text(), policy)
    out["removed"] = removed
    body, err = to_body(keep)
    if body is None:
        return {**out, "status": "not_wrappable", "reason": err}
    out["body"] = body
    tries = {}
    for r in CANDIDATES:
        asm, err = compile_template(render_spec_gate_tainted(body, attacker_reg=r))
        if asm is None:
            return {**out, "status": "not_wrappable", "reason": f"template does not compile: {err}"}
        res = PL.lift_text(asm)
        tries[r] = {k: res.get(k) for k in ("status", "reason", "mode", "transmit_kind", "K", "x")}
        if res["status"] == "wrappable":
            res = drop_broken_training(asm, res)
            if res["status"] != "wrappable":
                tries[r]["status"], tries[r]["reason"] = res["status"], res["reason"]
                continue
            return {**out, "status": "wrappable", "attacker_reg": r, "lift": res, "tries": tries}
    return {**out, "status": "not_wrappable", "reason": "no input register reaches a cache transmit",
            "tries": tries}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--groups", required=True, help="file with one violation group name per line")
    ap.add_argument("--variant", default="original")
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--policy", choices=("masks", "all"), default=POLICY)
    a = ap.parse_args(argv)
    groups = [g.strip() for g in open(a.groups) if g.strip()]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(lift_group, groups, [a.variant] * len(groups), [a.policy] * len(groups)))
    with open(out / "lift_revizor.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    import collections
    print(collections.Counter(r["status"] for r in rows))
    print(collections.Counter(r.get("reason", "").split(":")[0] for r in rows if r["status"] != "wrappable"))


if __name__ == "__main__":
    main()
