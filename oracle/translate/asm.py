"""Assembler helpers for the translation layer: assemble x86-64 text with
llvm-mc, read back the .text bytes and relocations, and find instruction
offsets. Byte identity of the assembled .text (plus identical relocations) is
the fidelity test for every rewrite this package makes: a rewrite that keeps
the bytes keeps the program.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

_LLVM_DIRS = ("/opt/homebrew/opt/llvm/bin", "/usr/local/opt/llvm/bin", "/usr/lib/llvm-18/bin",
              "/usr/lib/llvm-17/bin", "/usr/lib/llvm-16/bin")


def _tool(name: str) -> str:
    env = os.environ.get("SPECEXEC_" + name.upper().replace("-", "_"))
    if env:
        return env
    found = shutil.which(name)
    if found:
        return found
    for d in _LLVM_DIRS:
        p = Path(d) / name
        if p.exists():
            return str(p)
    raise FileNotFoundError(f"{name} not found (set SPECEXEC_{name.upper().replace('-', '_')})")


def have_llvm() -> bool:
    try:
        _tool("llvm-mc"), _tool("llvm-objcopy"), _tool("llvm-objdump"), _tool("llvm-nm")
        return True
    except FileNotFoundError:
        return False


@dataclass
class Assembled:
    ok: bool
    text: bytes = b""
    relocs: tuple = ()
    symbols: dict | None = None   # name -> .text offset (defined symbols only)
    error: str = ""


def assemble(src: str, syntax: str = "att") -> Assembled:
    """Assemble `src` as an x86-64 ELF object. `syntax` is "att" or "intel"."""
    with tempfile.TemporaryDirectory() as d:
        s, o, b = Path(d, "in.s"), Path(d, "in.o"), Path(d, "text.bin")
        body = src if syntax == "att" else ".intel_syntax noprefix\n" + src
        s.write_text(body + "\n")
        r = subprocess.run([_tool("llvm-mc"), "-triple=x86_64-unknown-linux-gnu",
                            "-filetype=obj", "-o", str(o), str(s)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return Assembled(False, error=_first_error(r.stderr))
        subprocess.run([_tool("llvm-objcopy"), "-O", "binary", "--only-section=.text",
                        str(o), str(b)], check=True, capture_output=True)
        text = b.read_bytes() if b.exists() else b""
        rel = subprocess.run([_tool("llvm-objdump"), "-r", "--section=.text", str(o)],
                             capture_output=True, text=True).stdout
        relocs = tuple(ln.split() for ln in rel.splitlines()
                       if re.match(r"^[0-9a-f]{8,}\s", ln))
        nm = subprocess.run([_tool("llvm-nm"), "--defined-only", "-n", str(o)],
                            capture_output=True, text=True).stdout
        syms = {}
        for ln in nm.splitlines():
            parts = ln.split()
            if len(parts) == 3 and parts[1].lower() == "t":
                syms[parts[2]] = int(parts[0], 16)
        return Assembled(True, text, relocs, syms)


def _first_error(stderr: str) -> str:
    for ln in stderr.splitlines():
        if "error:" in ln:
            return ln.split("error:", 1)[1].strip()
    return stderr.strip()[:200]


def same_program(a: Assembled, b: Assembled) -> bool:
    """Identical .text bytes and identical relocations (offset, type, symbol)."""
    return a.ok and b.ok and a.text == b.text and a.relocs == b.relocs


def intel_to_att(src: str) -> tuple[str | None, str]:
    """Print Intel-syntax `src` back as AT&T with llvm-mc. Labels survive."""
    with tempfile.TemporaryDirectory() as d:
        s = Path(d, "in.s")
        s.write_text(".intel_syntax noprefix\n" + src + "\n")
        r = subprocess.run([_tool("llvm-mc"), "-triple=x86_64-unknown-linux-gnu",
                            "--output-asm-variant=0", str(s)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            return None, _first_error(r.stderr)
        return r.stdout, ""
