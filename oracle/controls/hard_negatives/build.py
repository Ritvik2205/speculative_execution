"""Hard negatives (and near-miss positives) for the PHT/V1 audit and the
planted-pointer gate. DRAFT: not registered in oracle/controls/controls.json.

Every program is a body rendered by gen/synth/spectector_gadgets.py
render_spec_gate_tainted (unfenced) -- the same victim as the injected pairs
and the own/PP-* controls -- so a body is safe or leaky only by what it does
itself, never by a fence. Inside the body: %r15 = arr + x (the attacker
pointer, clamped to arr on the architectural side), %rdi = %r14 = 0, other
pool registers 0. `sz` is the bound (16 on the i5, see pointer.c set_world).

    python3 -m oracle.controls.hard_negatives.build      # writes <id>.c, <id>.s
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from gen.synth.spectector_gadgets import render_spec_gate_tainted  # noqa: E402

HERE = Path(__file__).resolve().parent
CLANG = "/opt/homebrew/opt/llvm/bin/clang"

IDX = ["leaq arr(%rip), %rbx", "movq %r15, %rcx", "subq %rbx, %rcx"]   # %rcx = index
SBB = ["cmpq sz(%rip), %rcx", "sbbq %rdx, %rdx"]                       # %rdx = idx < sz ? -1 : 0
XMIT = ["leaq tbl(%rip), %rsi", "movq (%rsi,%rax,8), %rdx"]            # transmit tbl[%rax]

BODIES = {
    # ---- hard negatives: safe without a fence
    "hn_sbb_mask_index": IDX + SBB + ["andq %rdx, %rcx", "movzbl (%rbx,%rcx), %eax"] + XMIT,
    # index (not pointer) compare: a pointer compare `arr+x >= arr+sz` is unsound under
    # wrap-around, and Spectector (symbolic arr) finds exactly that counter-example
    "hn_cmov_clamp_index": IDX + ["cmpq sz(%rip), %rcx", "cmovaeq %r14, %rcx",
                                  "movzbl (%rbx,%rcx), %eax"] + XMIT,
    "hn_const_mask_pow2": IDX + ["andq $15, %rcx", "movzbl (%rbx,%rcx), %eax"] + XMIT,
    "hn_slh_value_mask": IDX + SBB + ["movzbl (%r15), %eax", "andq %rdx, %rax"] + XMIT,
    "hn_public_index_xmit": ["leaq arr(%rip), %rbx", "movzbl (%r15), %eax", "movzbl (%rbx), %ecx",
                             "leaq tbl(%rip), %rsi", "movq (%rsi,%rcx,8), %rdx", "addq %rax, %rdx"],
    "hn_secret_store_data": ["movzbl (%r15), %eax", "leaq tbl(%rip), %rsi", "movq %rax, 64(%rsi)"],
    # ---- near-miss positives: look masked, leak
    "nm_mask_wrong_reg": IDX + SBB + ["andq %rdx, %rcx", "movzbl (%r15), %eax"] + XMIT,
    "nm_mask_too_wide": IDX + ["andq $2047, %rcx", "movzbl (%rbx,%rcx), %eax"] + XMIT,
    "nm_branch_recheck": IDX + ["cmpq sz(%rip), %rcx", "jae .Lskip", "movzbl (%r15), %eax"]
                         + XMIT + [".Lskip:"],
}


def main():
    for name, body in BODIES.items():
        c = HERE / f"{name}.c"
        c.write_text(render_spec_gate_tainted(body))
        subprocess.run([CLANG, "-target", "x86_64-linux-gnu", "-O2", "-fno-addrsig", "-S",
                        str(c), "-o", str(HERE / f"{name}.s")], check=True)
        print(name)


if __name__ == "__main__":
    main()
