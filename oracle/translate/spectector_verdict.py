"""Turn one Spectector run (its --stats JSON, its stdout, the program it read)
into a verdict that does not overstate what was proved.

Spectector says "safe" in several situations where it proved nothing
(docs/research/2026-11-18-verifier-internals.md, branch
research/verifier-internals; source lines are spectector@839bec7d):

  * the step budget ran out: the truncated trace is checked as if complete
    (spectector_noninter.pl:62-66; seen only on stdout, as
    "maximum number of steps reached");
  * the solver said unknown: path status `unknown_noninter`, `global_timeout`
    or `conc_error` while the program status stays `safe`
    (spectector_noninter.pl:74-77,246-252); concolic next-path queries that
    came back `unknown` leave paths unexplored (concolic.pl:150-160);
  * the path halted at a call to an undeclared label or at an indirect jump
    (`unknown_labels`, `indirect_jumps` in the path stats);
  * an instruction it does not model was skipped or stopped a path
    (`unsupported_ins` on ANY path, not only path 0);
  * Spectector-Combined `-v 2` on a program with no `endbr`: nothing is
    speculated (semanticsv2.pl:43);
  * the class has no mechanism in the requested model;
  * the program holds `sfence` or `mfence`: Spectector translates both to its
    speculation barrier `spbarr` (x86_table.pl:25-27 in both pinned images),
    but only `lfence` is counted as one here; on hardware `sfence` orders
    stores only, and conformance sample F-3 leaks through it (amendment
    2026-12-08, Spectector judge, rule J1).

A run killed at the time limit after printing a leak witness
(`[Found data leak]` / `[Found control leak]`) is a leak: the counterexample
does not depend on the run finishing (`judge_unfinished`; amendment
2026-12-08, rule J2). A killed run with no witness stays unrunnable.

`judge` returns SAFE only when none of these hold, and ABSTAIN (with the
reasons) otherwise. A leak is returned only when the leaking path itself ran
with no unsupported instruction; Spectector stops at the first leaking path,
so that is the last path in the stats. Under the verdict mapping (ticket
"Verdict mapping onto the leak definition") Spectector's leak is a model
leak: evidence, not the primary leak.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

LEAK = "leak"
SAFE = "safe"
ABSTAIN = "abstain"
UNRUNNABLE = "unrunnable"

STEP_LIMIT_MSG = "maximum number of steps reached"
_LEAK_STATUSES = {"data", "control"}
# Mechanism each `-v` digit models (Spectector-Combined); upstream is "1".
_MECHANISM = {"1": "SPECTRE_V1", "2": "SPECTRE_V2", "4": "SPECTRE_V4", "5": "RET2SPEC"}
# Which digit's mechanism is the one that can judge a class at all.
NON_CLASS = {"BENIGN", "BROKEN", "INVALID", "UNKNOWN", ""}
CLASS_MECHANISM = {"SPECTRE_V1": "1", "SPECTRE_V2": "2", "SPECTRE_V4": "4"}
_WEAK_FENCE = re.compile(r"^\s*(?:[\w.$]+:\s*)?(sfence|mfence)\b", re.M | re.I)
_WITNESS = re.compile(r"\[Found (data|control) leak\]")
_ENDBR = re.compile(r"^\s*(?:[\w.$]+:\s*)?endbr(?:32|64)\b", re.M)


@dataclass
class Judgement:
    verdict: str
    reasons: list[str] = field(default_factory=list)
    status: str | None = None
    n_paths: int = 0
    trace_length: int = 0

    def to_dict(self):
        return {"verdict": self.verdict, "reasons": self.reasons, "status": self.status,
                "n_paths": self.n_paths, "trace_length": self.trace_length}


def parse_stats(text: str) -> dict:
    """The last JSON object in a --stats file (the file may hold several,
    comma-separated, with a trailing comma)."""
    text = text.strip().rstrip(",")
    objs = json.loads("[" + text + "]") if text else []
    return objs[-1] if objs else {}


def paths_of(stats: dict) -> list[dict]:
    p = stats.get("paths", {}) or {}
    n = p.get("length")
    keys = sorted((k for k in p if k.isdigit()), key=int)
    if n is not None and len(keys) != n:
        # Missing path records: treat as unknown, never as clean.
        return [p[k] for k in keys] + [{"status": "missing"}] * (n - len(keys))
    return [p[k] for k in keys]


def judge(stats: dict, stdout: str = "", versions: str | None = None,
          program_text: str = "", vuln_class: str | None = None) -> Judgement:
    """Verdict for one finished Spectector run. `versions` is the `-v` digits
    passed (None = upstream, conditional branches only)."""
    v = versions or "1"
    status = stats.get("status")
    paths = paths_of(stats)
    j = Judgement(ABSTAIN, status=status, n_paths=len(paths))
    if not stats or status is None or not paths:
        j.verdict = UNRUNNABLE
        j.reasons.append("no stats or no path recorded")
        return j

    if vuln_class is not None:
        need = CLASS_MECHANISM.get(vuln_class)
        # BENIGN / BROKEN / unlabelled samples are judged under whatever
        # mechanism was requested; only a named leak class can fall outside.
        if vuln_class in NON_CLASS:
            pass
        elif need is None or need not in v:
            j.reasons.append(f"class {vuln_class} is outside the model (-v {v})")

    if status in _LEAK_STATUSES:
        leaking = [p for p in paths if p.get("status") in _LEAK_STATUSES]
        lp = leaking[-1] if leaking else paths[-1]
        if (lp.get("unsupported_ins") or 0) > 0:
            j.reasons.append("leaking path skipped an unsupported instruction")
        if j.reasons:
            return j
        j.verdict = LEAK
        j.trace_length = int(lp.get("trace_length") or 0)
        return j

    if status != "safe":
        j.reasons.append(f"program status {status!r}")
    for k, p in enumerate(paths):
        ps = p.get("status")
        if ps != "safe":
            j.reasons.append(f"path {k} status {ps!r}")
        if (p.get("unsupported_ins") or 0) > 0:
            j.reasons.append(f"path {k}: {p['unsupported_ins']} unsupported instruction(s)")
        if p.get("unknown_labels"):
            j.reasons.append(f"path {k} halted at undeclared label(s) {p['unknown_labels']}")
        # Upstream stops the path at an indirect jump; the combined fork
        # (any `-v`) executes it architecturally.
        if p.get("indirect_jumps") and versions is None:
            j.reasons.append(f"path {k} halted at indirect jump(s)")
        for c in p.get("concolic_stats") or []:
            if c.get("status") not in ("sat", "unsat"):
                j.reasons.append(f"path {k}: next-path query {c.get('status')!r}")
                break
    if STEP_LIMIT_MSG in stdout:
        j.reasons.append("step budget reached")
    if "2" in v and program_text and not _ENDBR.search(program_text):
        j.reasons.append("-v 2 on a program with no endbr: nothing is speculated")
    weak = sorted({m.group(1).lower() for m in _WEAK_FENCE.finditer(program_text or "")})
    if weak:
        j.reasons.append(f"Spectector treats {'/'.join(weak)} as a speculation barrier; "
                         "only lfence counts (rule J1)")
    if not j.reasons:
        j.verdict = SAFE
    return j


def judge_unfinished(stdout: str, rc: str, versions: str | None = None,
                     vuln_class: str | None = None) -> Judgement:
    """Verdict for a run that did not finish (killed or non-zero exit, no stats).

    A printed leak witness is a leak (rule J2): Spectector prints it only after
    finding a concrete counterexample in its model. Without stats the leaking
    path's unsupported-instruction count is unknown, so a witness whose stdout
    reports a skipped instruction abstains. A class outside the requested model
    abstains as in `judge`. Anything else is unrunnable."""
    why = "killed at the time limit" if rc == "137" else f"exit {rc}"
    m = _WITNESS.search(stdout or "")
    if not m:
        return Judgement(UNRUNNABLE, [f"Spectector did not finish ({why})"])
    j = Judgement(ABSTAIN, status=m.group(1))
    v = versions or "1"
    if vuln_class is not None and vuln_class not in NON_CLASS:
        need = CLASS_MECHANISM.get(vuln_class)
        if need is None or need not in v:
            j.reasons.append(f"class {vuln_class} is outside the model (-v {v})")
    if re.search(r"unsupported", stdout or "", re.I):
        j.reasons.append("run reported an unsupported instruction before the witness")
    if j.reasons:
        return j
    j.verdict = LEAK
    j.reasons.append(f"leak witness printed before Spectector stopped ({why}; rule J2)")
    return j
