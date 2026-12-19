"""Expanded hard-negative probe set: each mechanism of build.py rendered in five
variants, plus a plain positive per variant as its pair partner.

Owner decision 2026-12-19 (ticket "Freeze and re-score the PHT verified set"):
a separate probe set (not oracle/controls/controls.json), expanded from 9 to
about 45 programs so non-fence pairs can score detectors with clustered
intervals. The rule below is fixed by prereg amendment 2026-12-19 (second)
before any verifier runs on the expanded files.

Variants change only how the secret is read, how it is transmitted, or which
scratch registers hold it. None changes the mechanism that makes a body safe or
leaky:

  b8   byte secret (movzbl), transmit tbl[secret*8]            (build.py as drafted)
  b64  byte secret, transmit tbl[secret<<6]                    (cache-line stride)
  b12  byte secret, transmit tbl[secret<<12]                   (page stride, as Kocher's PoC)
  ar   b8 with the attacker pointer in %r13 instead of %r15    (register allocation)
  rs   b8 with scratch registers renamed rcx->r8, rdx->r9, rsi->r10

Word-secret variants (movq secret, transmit tbl[secret*8] or deref) were tried
first and dropped before any verifier ran: the lift found no in-world transmit for
tbl[word*8], and an 8-byte read at arr+x (x < 16) overlaps the secret right after
arr architecturally, so every deref variant, the plain positive included, was
broken by construction.

Cells left out by rule (the variant has no meaning for the mechanism):
  hn_secret_store_data  b64, b12: there is no transmit to vary (stores secret as data)
Clusters for statistics: the mechanism (9 clusters, plus `pos`).
Pairs: every hn_* and nm_* program with the `pos` program of the same variant,
and nm_mask_wrong_reg / hn_sbb_mask_index, nm_mask_too_wide / hn_const_mask_pow2,
nm_branch_recheck / hn_cmov_clamp_index of the same variant (near miss vs the
hardening it fails to be).

    python3 -m oracle.controls.hard_negatives.build_expanded   # writes expanded/<id>.{c,s}, manifest.json
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from gen.synth.spectector_gadgets import render_spec_gate_tainted  # noqa: E402
from oracle.controls.hard_negatives.build import BODIES, CLANG, IDX, SBB  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "expanded"
VARIANTS = ("b8", "b64", "b12", "ar", "rs")
EXPECTED = {**{k: "safe" for k in BODIES if k.startswith("hn_")},
            **{k: "leak" for k in BODIES if k.startswith("nm_")}, "pos": "leak"}
SKIP = {("hn_secret_store_data", "b64"), ("hn_secret_store_data", "b12")}
NEAR_MISS_PAIR = {"nm_mask_wrong_reg": "hn_sbb_mask_index", "nm_mask_too_wide": "hn_const_mask_pow2",
                  "nm_branch_recheck": "hn_cmov_clamp_index"}
XMIT8 = ["leaq tbl(%rip), %rsi", "movq (%rsi,%rax,8), %rdx"]
XMIT64 = ["shlq $6, %rax", "leaq tbl(%rip), %rsi", "movq (%rsi,%rax), %rdx"]
XMIT12 = ["shlq $12, %rax", "leaq tbl(%rip), %rsi", "movq (%rsi,%rax), %rdx"]
BASE = {**BODIES, "pos": ["movzbl (%r15), %eax"] + XMIT8}


def variant(name: str, v: str) -> list[str]:
    body = list(BASE[name])
    if v == "b64":
        body = _swap_xmit(body, XMIT64)
    elif v == "b12":
        body = _swap_xmit(body, XMIT12)
    elif v == "ar":
        body = [l.replace("%r15", "%r13") for l in body]
    if v == "rs":
        ren = {"%rcx": "%r8", "%ecx": "%r8d", "%rdx": "%r9", "%rsi": "%r10"}
        body = [re.sub(r"%(rcx|ecx|rdx|rsi)\b", lambda m: ren["%" + m.group(1)], l) for l in body]
    return body


def _swap_xmit(body: list[str], new: list[str]) -> list[str]:
    """Replace the tbl[%rax*8] transmit (or, for hn_public_index_xmit, the public-index
    transmit tbl[%rcx*8]) with the variant's form on the same index register."""
    out, i = [], 0
    while i < len(body):
        if body[i] == "leaq tbl(%rip), %rsi" and i + 1 < len(body) and body[i + 1].startswith("movq (%rsi,"):
            reg = re.match(r"movq \(%rsi,(%\w+),8\)", body[i + 1]).group(1)
            out += [l.replace("%rax", reg) for l in new]
            i += 2
            continue
        out.append(body[i])
        i += 1
    return out


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for name in BASE:
        for v in VARIANTS:
            if (name, v) in SKIP:
                continue
            pid = f"{name}__{v}"
            c, s = OUT / f"{pid}.c", OUT / f"{pid}.s"
            c.write_text(render_spec_gate_tainted(variant(name, v), attacker_reg="r13" if v == "ar" else "r15"))
            subprocess.run([CLANG, "-target", "x86_64-linux-gnu", "-O2", "-fno-addrsig", "-S", str(c), "-o", str(s)],
                           check=True)
            rows.append({"id": f"own/HX-{pid}", "mechanism": name, "variant": v, "expected": EXPECTED[name],
                         "expected_basis": "reasoned", "path": str(s.relative_to(ROOT)),
                         "sha256": hashlib.sha256(s.read_bytes()).hexdigest()})
    ids = {(r["mechanism"], r["variant"]) for r in rows}
    pairs = []
    for r in rows:
        m, v = r["mechanism"], r["variant"]
        if m != "pos" and ("pos", v) in ids:
            pairs.append({"leak": f"own/HX-pos__{v}" if m.startswith("hn_") else r["id"],
                          "safe": r["id"] if m.startswith("hn_") else None, "kind": "vs_plain", "variant": v,
                          "mechanism": m})
        if m in NEAR_MISS_PAIR and (NEAR_MISS_PAIR[m], v) in ids:
            pairs.append({"leak": r["id"], "safe": f"own/HX-{NEAR_MISS_PAIR[m]}__{v}", "kind": "near_miss",
                          "variant": v, "mechanism": m})
    pairs = [p for p in pairs if p["safe"]]            # nm vs pos is leak/leak: not a pair
    (OUT / "manifest.json").write_text(json.dumps({"rule": "build_expanded.py docstring", "programs": rows,
                                                   "pairs": pairs}, indent=1) + "\n")
    print(f"{len(rows)} programs, {len(pairs)} pairs "
          f"({sum(p['kind'] == 'vs_plain' for p in pairs)} vs plain, {sum(p['kind'] == 'near_miss' for p in pairs)} near miss)")


if __name__ == "__main__":
    main()
