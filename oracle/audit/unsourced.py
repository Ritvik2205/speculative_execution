"""Map the assumed and unsourced training rows to the programs they were cut from.

"Audit of assumed and unsourced rows" (ticket 14), program-level framing: the
rows are 15-35 instruction windows, which no verifier but Spectector can judge
(ticket 35). The audit instead asks whether each row's *source program* carries
the row's label. This module only builds the row -> program table. It joins no
verifier output: shares are computed after the PHT round 1 report, so that no
audit number exists before round 1 is done (prereg section 1).

    python3 -m oracle.audit.unsourced --out oracle/audit/inputs/unsourced_programs.jsonl

One record per row: key (sha1 of the sequence joined by newlines), the row's
label and class, the source family, the source program (path relative to the
upstream repository), whether that program is on disk, and the round 1 sample
id when the same binary is already a round 1 sample.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LABELS = ROOT / "eval/pairs/data/v2/gine_train_labels.jsonl"
SAMPLES = ROOT / "oracle/audit/inputs/pht_samples.jsonl"
KOCHER = ROOT / "oracle/controls/third_party/spectector-benchmarks"
# Fetched for this audit (never committed):
#   FastSpec: the repository's dataset/dataset_a* archive at commit 813230aa, only the
#     spectre_train files the rows name extracted here.
#   SafeSide: google/safeside at 31dca2da, demos rebuilt with the v53 ingest recipe
#     (clang++ -target x86_64-apple-macos -O<n> -S -fno-exceptions -DSAFESIDE_LINUX=1).
FS_DATASET = ROOT / "oracle/build/ext/fastspec_dataset"
SAFESIDE_ASM = ROOT / "oracle/build/ext/safeside_asm"
_NORM = {"callq": "call", "retq": "ret", "jmpq": "jmp"}

DEBIAN = ("v54/data/benign_x86_64_gcc.jsonl", "v54/data/benign_x86_64_gcc_O0_hoff.jsonl",
          "v54/data/benign_filler_x86_64.jsonl")
V54 = ("v54/data/v54_train.jsonl", "v54/data/v54_test.jsonl")


def key(seq: list[str]) -> str:
    return hashlib.sha1("\n".join(seq).encode()).hexdigest()


def family(row: dict) -> str:
    if row["src"] in DEBIAN:
        return "debian"
    ext = row.get("external_source")
    if ext:
        return ext
    group = row.get("group", "")
    return "c_vulns" if group.startswith("base_") else group.split("_")[0] or "unknown"


def program(row: dict) -> str | None:
    """Source program relative to its upstream repository, or None."""
    sf = row.get("source_file") or row.get("file")
    if not sf:
        return None
    for marker in ("spectector-benchmarks/", "FastSpec/", "safeside_asm/"):
        if marker in sf:
            return sf.split(marker, 1)[1]
    return sf


def kocher_sample_id(rel: str) -> str | None:
    """target/clang/NN/variant.oX.s -> kocher/clang/NN/variant.oX (round 1 only has clang)."""
    parts = rel.split("/")
    if len(parts) == 4 and parts[0] == "target" and parts[1] == "clang":
        return f"kocher/clang/{parts[2]}/{parts[3][:-2]}"
    return None


def mnemonics(lines) -> list[str]:
    out = []
    for x in lines:
        x = x.split("#")[0].strip()
        if not x or x.startswith((".", ";")) or x.endswith(":"):
            continue
        m = x.split()[0]
        out.append(_NORM.get(m, m))
    return out


def window_in(seq: list[str], path: Path) -> bool:
    """The row's mnemonic sequence occurs contiguously in the program."""
    hay = " " + " ".join(mnemonics(path.read_text(errors="replace").splitlines())) + " "
    return (" " + " ".join(mnemonics(seq)) + " ") in hay


def build() -> list[dict]:
    sample_ids = {json.loads(l)["sample_id"] for l in SAMPLES.open()}
    out = []
    for line in LABELS.open():
        row = json.loads(line)
        if row["src"] not in DEBIAN + V54:
            continue
        fam, prog = family(row), program(row)
        path, sample = None, None
        if fam == "spectector-benchmarks" and prog:
            path = KOCHER / prog
            sid = kocher_sample_id(prog)
            sample = sid if sid in sample_ids else None
        elif fam == "fastspec" and prog:
            path = FS_DATASET / prog.split("dataset/", 1)[-1]
        elif fam == "safeside" and prog:
            path = SAFESIDE_ASM / prog
        elif fam == "c_vulns" and prog:
            path = ROOT / prog
        on_disk = bool(path and path.exists())
        out.append({"key": key(row["sequence"]), "label": row["label"],
                    "class": row.get("class9", "BENIGN" if fam == "debian" else None),
                    "family": fam, "program": prog, "program_on_disk": on_disk,
                    "window_in_program": window_in(row["sequence"], path) if on_disk else None,
                    "round1_sample": sample, "src": row["src"]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    rows = build()
    with open(a.out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    c = collections.Counter((r["family"], r["program_on_disk"], r["window_in_program"]) for r in rows)
    print(f"{len(rows)} rows, {len({r['program'] for r in rows if r['program']})} distinct programs")
    for (fam, disk, win), n in sorted(c.items(), key=str):
        print(f"  {fam:22} on_disk={disk!s:5} window_in_program={win!s:5} {n}")
    print(f"  round 1 samples: {sum(r['round1_sample'] is not None for r in rows)} rows")


if __name__ == "__main__":
    main()
