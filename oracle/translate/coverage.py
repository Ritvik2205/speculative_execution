"""How much of each labelled set the translation layer can hand to Spectector
without loss.

Static pass (no verifier run): for every sample, build the AT&T program a
verifier would read, check it assembles, apply the Spectector rewrite
(oracle/translate/gas.py) and require identical machine code, and list what
Spectector cannot model. Parse pass (--parse): run Spectector `-a none` on
the statically lossless programs and count the `unsupported_ins(...)` and
`unknown_pc(...)` it prints, which is the parser's own verdict on the text.

Sets:
  conformance     oracle/conformance/samples (45, AT&T)
  kocher          Kocher's examples as compiled for the Spectector paper (150, AT&T)
  revizor_hw      Revizor programs from the i5 hardware labels (Intel), originals
                  and variants, oracle/revizor/results/hw_label_261007
  corpus:<file>   x86_64 rows of a training/test JSONL (windows, not programs)

    python3 -m oracle.translate.coverage                 # static, all sets
    python3 -m oracle.translate.coverage --parse         # + Spectector parse pass
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from oracle.revizor_asm import load_program  # noqa: E402
from oracle.spectector_oracle import _DOCKER_IMAGE, _container_cmd  # noqa: E402
from oracle.translate import asm as _asm  # noqa: E402
from oracle.translate.gas import normalize  # noqa: E402

OUT = ROOT / "oracle" / "translate" / "results"
CORPORA = ["v54/data/v54_train.jsonl", "v54/data/v54_test.jsonl", "v55/data/v55_train.jsonl"]
KOCHER = ROOT / "oracle" / "controls" / "third_party" / "spectector-benchmarks"
HW = ROOT / "oracle" / "revizor" / "results" / "hw_label_261007"

_OBJDUMP_TARGET = re.compile(r"\bj[a-z]+\s+(0x)?[0-9a-f]+\s+<")
_PLACEHOLDER = re.compile(r"<[A-Za-z_]+>")
_LABEL_DEF = re.compile(r"^\s*([\w.$]+):")
_BRANCH = re.compile(r"^\s*(j[a-z]+|call[qlw]?|loop\w*)\s+([\w.$]+)\s*$")


def _record(set_name, sid, text, meta=None, pre_loss=None):
    r = {"set": set_name, "id": sid, "meta": meta or {}}
    if pre_loss:
        r.update(status="lossy", losses=pre_loss, fidelity="not built")
        return r, None
    n = normalize(text)
    r["changes"], r["losses"], r["fidelity"] = n.changes, n.losses, n.fidelity
    if n.fidelity == "unassemblable":
        r["status"] = "unassemblable"
        r["losses"] = [f"does not assemble: {n.error}"]
    elif n.fidelity != "identical":
        r["status"] = "lossy"
        r["losses"] = n.losses + [f"rewrite changed the machine code {n.error}".strip()]
    elif n.losses:
        r["status"] = "lossy"
    else:
        r["status"] = "lossless"
    return r, (n.text if r["status"] == "lossless" else None)


def conformance():
    m = json.loads((ROOT / "oracle/conformance/manifest.json").read_text())["samples"]
    for x in m:
        yield _record("conformance", x["id"], (ROOT / "oracle/conformance" / x["file"]).read_text(),
                      {"class": x["class"], "expected": x["expected"]})


def kocher():
    ctl = json.loads((ROOT / "oracle/controls/controls.json").read_text())["controls"]
    for c in ctl:
        if not c["id"].startswith("kocher/"):
            continue
        p = KOCHER / c["location"]["path"]
        if not p.exists():
            yield {"set": "kocher", "id": c["id"], "status": "missing",
                   "losses": ["file not fetched"]}, None
            continue
        yield _record("kocher", c["id"], p.read_text(),
                      {"class": c["class"], "role": c["role"], "expected": c.get("expected"),
                       "published": (c.get("published") or {}).get("spectector_paper")})


def revizor_hw():
    for p in sorted(glob.glob(str(HW / "*" / "*" / "*" / "program.asm"))):
        rel = Path(p).relative_to(HW)
        cls, viol, variant = rel.parts[0], rel.parts[1], rel.parts[2]
        src = "\n".join(load_program(p))
        att, err = _asm.intel_to_att(src)
        meta = {"class": cls.upper(), "variant": variant, "violation": viol}
        if att is None:
            yield {"set": "revizor_hw", "id": str(rel.parent), "meta": meta,
                   "status": "unassemblable", "losses": [f"Intel text does not assemble: {err}"]}, None
            continue
        a, b = _asm.assemble(src, "intel"), _asm.assemble(att)
        if not _asm.same_program(a, b):
            yield {"set": "revizor_hw", "id": str(rel.parent), "meta": meta, "status": "lossy",
                   "losses": ["Intel->AT&T changed the machine code"]}, None
            continue
        yield _record("revizor_hw", str(rel.parent), att, meta)


def corpus(path):
    name = Path(path).stem
    for k, line in enumerate(open(ROOT / path)):
        row = json.loads(line)
        if row.get("arch") != "x86_64":
            continue
        seq = row.get("sequence") or []
        text = "\n".join(seq)
        pre = []
        if any(_OBJDUMP_TARGET.search(s) for s in seq):
            pre.append("branch target is an objdump address annotation")
        if _PLACEHOLDER.search(text):
            pre.append("name neutralised to a placeholder (e.g. <fn>)")
        defined = {m.group(1) for s in seq if (m := _LABEL_DEF.match(s))}
        dangling = sorted({m.group(2) for s in seq if (m := _BRANCH.match(s.replace("\t", " ")))
                           and m.group(2) not in defined})
        if dangling:
            pre.append("branch target outside the window")
        meta = {"label": row.get("label"), "augmentation": row.get("augmentation")}
        if pre:
            yield _record(f"corpus:{name}", f"{name}:{k}", text, meta, pre_loss=pre)
        else:
            yield _record(f"corpus:{name}", f"{name}:{k}", text, meta)


def corpus_arch_counts(path):
    c = collections.Counter(json.loads(l).get("arch") for l in open(ROOT / path))
    return dict(c)


def parse_pass(items, batch="parse"):
    """Spectector `-a none` on each (id, text); returns id -> {uns, unknown}."""
    d = ROOT / "oracle" / "build" / "translate" / batch
    d.mkdir(parents=True, exist_ok=True)
    names = {}
    for k, (sid, text) in enumerate(items):
        f = f"p{k:05d}"
        names[f] = sid
        (d / f"{f}.s").write_text(text)
    script = f"cd /work/{d.relative_to(ROOT)} ; for f in p*.s; do b=${{f%.s}}; " \
             f"timeout -s KILL 120 run-spectector $f -a none > $b.parse 2>&1; echo $? > $b.prc; done"
    cmd = _container_cmd(str(ROOT), "/work", script, image=_DOCKER_IMAGE)
    if cmd[0] == "docker":
        cmd.insert(2, "--platform=linux/amd64")
    subprocess.run(cmd, capture_output=True, text=True)
    out = {}
    for f, sid in names.items():
        t = (d / f"{f}.parse").read_text(errors="replace") if (d / f"{f}.parse").exists() else ""
        rc = (d / f"{f}.prc").read_text().strip() if (d / f"{f}.prc").exists() else "?"
        uns = sorted(set(re.findall(r"unsupported_ins\(\s*([^\s,)]+)", t)))
        unk = sorted(set(re.findall(r"unknown_pc\(([^)]*)\)", t)))
        out[sid] = {"rc": rc, "unsupported": uns, "unknown_pc": unk}
    return out


def summarize(rows):
    by = collections.defaultdict(collections.Counter)
    why = collections.defaultdict(collections.Counter)
    for r in rows:
        by[r["set"]][r["status"]] += 1
        for w in r.get("losses", []):
            why[r["set"]][re.sub(r"line \d+: .*", "self-relative target inside an instruction", w)] += 1
    return by, why


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--sets", default="conformance,kocher,revizor_hw,corpus")
    ap.add_argument("--parse", action="store_true", help="also run Spectector -a none")
    ap.add_argument("--parse-limit", type=int, default=0,
                    help="cap programs per set for the parse pass (0 = all)")
    a = ap.parse_args(argv)
    sets = a.sets.split(",")
    gens = []
    if "conformance" in sets:
        gens.append(conformance())
    if "kocher" in sets:
        gens.append(kocher())
    if "revizor_hw" in sets:
        gens.append(revizor_hw())
    if "corpus" in sets:
        gens += [corpus(p) for p in CORPORA if (ROOT / p).exists()]
    rows, texts = [], []
    for g in gens:
        for r, t in g:
            rows.append(r)
            if t is not None:
                texts.append((r, t))
    if a.parse and texts:
        per = collections.defaultdict(list)
        for r, t in texts:
            per[r["set"]].append((r, t))
        for s, lst in per.items():
            if a.parse_limit:
                lst = lst[: a.parse_limit]
            res = parse_pass([(r["id"], t) for r, t in lst], batch="parse_" + re.sub(r"\W", "_", s))
            for r, _ in lst:
                p = res[r["id"]]
                r["parse"] = p
                if p["rc"] != "0":
                    r["status"] = "parser_failed"
                elif p["unsupported"] or p["unknown_pc"]:
                    r["status"] = "lossy"
                    r.setdefault("losses", []).extend(
                        [f"Spectector parser: unsupported '{u}'" for u in p["unsupported"]]
                        + [f"Spectector parser: undeclared label {u}" for u in p["unknown_pc"]])
                else:
                    r["status"] = "lossless_parsed"
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "coverage.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    by, why = summarize(rows)
    summary = {"by_set": {k: dict(v) for k, v in by.items()},
               "loss_reasons": {k: dict(v.most_common(15)) for k, v in why.items()},
               "corpus_arch": {p: corpus_arch_counts(p) for p in CORPORA if (ROOT / p).exists()}}
    (OUT / "coverage_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
