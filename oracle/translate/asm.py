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
        apx = apx_instructions(o)
        if apx:
            return Assembled(False, error="assembles only as Intel APX, which pre-APX x86 (the i5) "
                                          "cannot run and Spectector does not model: " + apx[0])
        nm = subprocess.run([_tool("llvm-nm"), "--defined-only", "-n", str(o)],
                            capture_output=True, text=True).stdout
        syms = {}
        for ln in nm.splitlines():
            parts = ln.split()
            if len(parts) == 3 and parts[1].lower() == "t":
                syms[parts[2]] = int(parts[0], 16)
        return Assembled(True, text, relocs, syms)


_LEGACY_PREFIX = {0x66, 0x67, 0xF0, 0xF2, 0xF3, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65}
_OBJDUMP_LINE = re.compile(r"^\s*[0-9a-f]+:\s+((?:[0-9a-f]{2} )+)\s*(.*)$")


def apx_instructions(obj: Path) -> list[str]:
    """Instructions in `obj`'s .text that use Intel APX encodings: the REX2
    prefix (0xD5) or EVEX map 4 (0x62 with mmm = 4, APX-promoted legacy ops).
    LLVM 20's assembler accepts them without any -mcpu/-mattr gate, so text
    such as `sall %r8d, %esi` (no such x86 instruction: a register shift count
    must be %cl) silently assembles as APX `shl` with a new data destination,
    which means esi = r8d << 1."""
    out = []
    dump = subprocess.run([_tool("llvm-objdump"), "-d", "--section=.text", str(obj)],
                          capture_output=True, text=True).stdout
    for ln in dump.splitlines():
        m = _OBJDUMP_LINE.match(ln)
        if not m:
            continue
        bs = [int(x, 16) for x in m.group(1).split()]
        i = 0
        while i < len(bs) and bs[i] in _LEGACY_PREFIX:
            i += 1
        if i < len(bs) and (bs[i] == 0xD5 or (bs[i] == 0x62 and i + 1 < len(bs) and bs[i + 1] & 7 == 4)):
            out.append(m.group(2).strip())
    return out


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
