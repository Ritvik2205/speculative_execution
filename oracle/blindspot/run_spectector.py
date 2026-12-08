"""Spectector runs that fill the gaps in the blind-spot matrix.

Ticket "Blind-spot matrix" (.scratch/label-verification-replan/issues/10-blind-spot-matrix.md).
Everything goes through the translation layer (oracle/translate/spectector_run.run_batch),
so unproven SAFE is already abstain.

Runs (each writes oracle/blindspot/results/<name>.jsonl, one row per sample):
  kocher_upstream_noconf   upstream on Kocher's 150, our wrapper's default policy
                           (entry only, no --conf-file); the paper-config run is
                           oracle/translate/results/kocher_upstream.jsonl
  kocher_combined_v1       Spectector-Combined -v 1 on Kocher's 150, paper config
  conformance_combined     Spectector-Combined on all 45 suite samples, -v by class
  conformance_upstream_long  upstream on the samples that timed out at 300 s, 3600 s cap

    python3 -m oracle.blindspot.run_spectector RUN [RUN ...]

Kocher files are read from oracle/controls/third_party (fetch_third_party.sh); only ids
and verdicts are written.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from oracle.translate.spectector_run import Sample, run_batch  # noqa: E402

OUT = ROOT / "oracle" / "blindspot" / "results"
TP = ROOT / "oracle" / "controls" / "third_party"
VERSION_BY_CLASS = {"SPECTRE_V2": "2", "SPECTRE_V4": "4", "SPECTRE_RSB": "5"}  # everything else -v 1
LONG_IDS = ("L-1", "L-2")


def _sid(i: str) -> str:
    return re.sub(r"\W", "_", i)


def kocher(conf: bool) -> list[tuple[dict, Sample]]:
    cs = json.loads((ROOT / "oracle/controls/controls.json").read_text())["controls"]
    out = []
    for c in cs:
        if not c["id"].startswith("kocher/"):
            continue
        loc = c["location"]
        base = TP / loc["repo"].split("/")[1]
        cfg = (base / loc["spectector_config"]).read_text()
        entry = re.search(r"entries\(\[(\w+)\]\)", cfg).group(1)
        s = Sample(_sid(c["id"]), (base / loc["path"]).read_text(), entry, c["class"],
                   cfg if conf else None,
                   f"{loc['repo']}:{loc['spectector_config']}" if conf else None)
        out.append(({"id": c["id"], "role": c["role"], "expected": c["expected"],
                     "published": c.get("published", {}).get("spectector_paper")}, s))
    return out


def conformance(ids=None) -> list[tuple[dict, Sample]]:
    m = json.loads((ROOT / "oracle/conformance/manifest.json").read_text())["samples"]
    out = []
    for x in m:
        if ids and x["id"] not in ids:
            continue
        s = Sample(_sid(x["id"]), (ROOT / "oracle/conformance" / x["file"]).read_text(), "victim",
                   x["class"])
        out.append(({"id": x["id"], "class": x["class"], "expected": x["expected"]}, s))
    return out


def _go(name, pairs, versions=None, timeout=300):
    rows = []
    if versions == "by_class":
        groups: dict[str, list] = {}
        for meta, s in pairs:
            groups.setdefault(VERSION_BY_CLASS.get(meta["class"], "1"), []).append((meta, s))
        for v, ps in groups.items():
            res = run_batch([s for _, s in ps], v, timeout=timeout, batch=f"{name}_v{v}")
            rows += [{**r.to_dict(), **m, "versions": v} for (m, _), r in zip(ps, res)]
    else:
        res = run_batch([s for _, s in pairs], versions, timeout=timeout, batch=name)
        rows = [{**r.to_dict(), **m, "versions": versions} for (m, _), r in zip(pairs, res)]
    for r in rows:  # third-party samples: keep the verdict line, drop solver/trace output
        if r["id"].startswith("kocher/"):
            r["reasons"] = r["reasons"][:1]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(name, len(rows), flush=True)


RUNS = {
    "kocher_upstream_noconf": lambda: _go("kocher_upstream_noconf", kocher(False)),
    "kocher_combined_v1": lambda: _go("kocher_combined_v1", kocher(True), "1"),
    "conformance_combined": lambda: _go("conformance_combined", conformance(), "by_class"),
    "conformance_upstream_long": lambda: _go("conformance_upstream_long", conformance(LONG_IDS),
                                             None, 3600),
}

if __name__ == "__main__":
    for r in sys.argv[1:]:
        RUNS[r]()
