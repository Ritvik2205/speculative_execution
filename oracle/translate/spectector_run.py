"""Run Spectector on samples through the translation layer.

For each sample: check it assembles (llvm-mc; a sample no assembler accepts is
UNRUNNABLE, never judged), normalize it (oracle/translate/gas.py), refuse it
as ABSTAIN if the rewrite lost anything, run Spectector on the normalized
text, and judge the run (oracle/translate/spectector_verdict.py).

Samples run in one container per batch, so emulated-amd64 start-up is paid
once.

    python3 -m oracle.translate.spectector_run oracle/conformance/samples/v1_nofence.s \
        --entry victim [--versions 2] [--class SPECTRE_V1]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from oracle.spectector_oracle import (_DOCKER_IMAGE, _DOCKER_IMAGE_COMBINED,  # noqa: E402
                                      _container_cmd)
from oracle.translate import asm as _asm  # noqa: E402
from oracle.translate.gas import normalize  # noqa: E402
from oracle.translate.spectector_verdict import (ABSTAIN, UNRUNNABLE, judge, judge_unfinished,  # noqa: E402
                                                 parse_stats)

BUILD = ROOT / "oracle" / "build" / "translate"


@dataclass
class Sample:
    sample_id: str
    text: str                      # AT&T assembler text
    entry: str | None = None       # -e entry label; None = pc 0 (upstream default)
    vuln_class: str | None = None
    conf: str | None = None        # --conf-file contents (initial configuration)
    # Where the conf came from. Rule J3 (amendment 2026-12-08): a public-inputs
    # policy is passed only when the sample's own source declares it (e.g. the
    # Spectector paper's Kocher configs); we never write or tune one.
    conf_source: str | None = None
    # Harness text placed before the program after translation (never part of
    # the fidelity check); e.g. oracle/translate/revizor_inputs.prologue().
    prologue: str | None = None


@dataclass
class Result:
    sample_id: str
    verdict: str
    reasons: list[str] = field(default_factory=list)
    translation: dict = field(default_factory=dict)
    spectector: dict = field(default_factory=dict)
    verifier_version: str = ""

    def to_dict(self):
        return self.__dict__.copy()


def _flags(versions, window, steps):
    if not versions:
        return ""
    return (f" -v {versions} --skip-uns --parse-uns -w {window or 50}"
            f" --steps {steps or 20000}")


def prepare(s: Sample, target: str) -> tuple[Result | None, str]:
    """Pre-run checks. Returns (early Result or None, normalized text)."""
    a = _asm.assemble(s.text)
    if not a.ok:
        return Result(s.sample_id, UNRUNNABLE, [f"does not assemble: {a.error}"],
                      {"fidelity": "unassemblable"}), ""
    n = normalize(s.text, target=target)
    tr = {"fidelity": n.fidelity, "changes": n.changes, "losses": n.losses}
    if not n.lossless:
        why = n.losses or [f"rewrite changed the machine code ({n.error})" if n.error
                           else "rewrite changed the machine code"]
        return Result(s.sample_id, ABSTAIN, ["translation lost information: " + w for w in why],
                      tr), n.text
    return None, n.text


def run_batch(samples: list[Sample], versions: str | None = None, window=None,
              steps=None, timeout: int = 300, batch: str = "batch") -> list[Result]:
    from oracle.verifier_version import version_string
    image = _DOCKER_IMAGE_COMBINED if versions else _DOCKER_IMAGE
    vname = "spectector_combined" if versions else "spectector"
    ver = version_string(vname, image_tag=image)
    target = "combined" if versions else "upstream"
    d = BUILD / batch
    d.mkdir(parents=True, exist_ok=True)
    results: dict[str, Result] = {}
    todo: list[tuple[Sample, str]] = []
    for s in samples:
        if s.conf and not s.conf_source:
            raise ValueError(f"{s.sample_id}: conf given without conf_source (rule J3)")
        early, text = prepare(s, target)
        if early is not None:
            early.verifier_version = ver
            results[s.sample_id] = early
            continue
        if s.prologue:
            text = s.prologue + text
        (d / f"{s.sample_id}.s").write_text(text)
        if s.conf:
            (d / f"{s.sample_id}.conf").write_text(s.conf)
        todo.append((s, text))

    if todo:
        rel = d.relative_to(ROOT)
        lines = [f"cd /work/{rel}"]
        for s, _ in todo:
            sid = shlex.quote(s.sample_id)
            extra = _flags(versions, window, steps)
            if s.entry:
                extra += f" -e [{s.entry}]"
            if s.conf:
                extra += f" --conf-file {sid}.conf"
            lines.append(f"rm -f {sid}.json; timeout -s KILL {timeout} run-spectector {sid}.s "
                         f"-a noninter{extra} --stats {sid}.json > {sid}.out 2>&1; "
                         f"echo $? > {sid}.rc")
        script = " ; ".join(lines)
        cmd = _container_cmd(str(ROOT), "/work", script, image=image)
        if cmd[0] == "docker" and os.environ.get("SPECEXEC_DOCKER_PLATFORM", "linux/amd64"):
            cmd.insert(2, "--platform=" + os.environ.get("SPECEXEC_DOCKER_PLATFORM", "linux/amd64"))
        subprocess.run(cmd, capture_output=True, text=True,
                       timeout=(timeout + 30) * len(todo) + 120)
        for s, text in todo:
            sid = s.sample_id
            out = (d / f"{sid}.out").read_text(errors="replace") if (d / f"{sid}.out").exists() else ""
            rc = (d / f"{sid}.rc").read_text().strip() if (d / f"{sid}.rc").exists() else "?"
            js = d / f"{sid}.json"
            tr = {"fidelity": "identical", "changes": normalize(s.text, check=False, target=target).changes}
            if rc != "0" or not js.exists():
                ju = judge_unfinished(out, rc, versions=versions, vuln_class=s.vuln_class)
                tail = out.strip().splitlines()[-3:]
                results[sid] = Result(sid, ju.verdict, ju.reasons + tail, tr,
                                      {"status": ju.status, "finished": False}, ver)
                continue
            try:
                stats = parse_stats(js.read_text())
            except json.JSONDecodeError as e:
                results[sid] = Result(sid, UNRUNNABLE, [f"stats not JSON: {e}"], tr,
                                      verifier_version=ver)
                continue
            jg = judge(stats, out, versions=versions, program_text=text, vuln_class=s.vuln_class)
            results[sid] = Result(sid, jg.verdict, jg.reasons, tr,
                                  {"status": jg.status, "n_paths": jg.n_paths,
                                   "trace_length": jg.trace_length}, ver)
    return [results[s.sample_id] for s in samples]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--entry")
    ap.add_argument("--versions")
    ap.add_argument("--class", dest="vuln_class")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--batch", default="cli")
    a = ap.parse_args(argv)
    samples = [Sample(re.sub(r"\W", "_", Path(f).stem), Path(f).read_text(), a.entry,
                      a.vuln_class) for f in a.files]
    for r in run_batch(samples, a.versions, timeout=a.timeout, batch=a.batch):
        print(json.dumps(r.to_dict()))


if __name__ == "__main__":
    main()
