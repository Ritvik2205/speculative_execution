"""Ticket 50, step 2: run the flag-fault probes under the pinned Spectector images.

Same setting as PHT round 5 (oracle/audit/hw_spectector.py): upstream Spectector,
entry pc 0, no policy, revizor-inputs@1 prologue, oracle/translate/spectector_run
command and judge, 300 s. Spectector-Combined runs the same probes with -v 1
(informational). Expected verdicts were committed before the first run
(probes/expected.json, commit dcdd8225f).

    python3 -m oracle.translate.flag_fault.run_probes

Writes oracle/translate/flag_fault/results/probes.jsonl.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from oracle.spectector_oracle import _DOCKER_IMAGE, _DOCKER_IMAGE_COMBINED  # noqa: E402
from oracle.translate.revizor_inputs import VERSION as PRO_VERSION, prologue  # noqa: E402
from oracle.translate.spectector_run import Sample, run_batch  # noqa: E402

HERE = Path(__file__).resolve().parent
PROBES = HERE / "probes"
OUT = HERE / "results" / "probes.jsonl"


def image_digest(tag: str) -> str:
    r = subprocess.run(["docker", "image", "inspect", "--format", "{{json .RepoDigests}} {{.Id}}", tag],
                       capture_output=True, text=True)
    return r.stdout.strip()


def main() -> int:
    expected = {k: v for k, v in json.loads((PROBES / "expected.json").read_text()).items()
                if not k.startswith("_")}
    names = sorted(expected)
    digests = {"spectector": image_digest(_DOCKER_IMAGE), "combined": image_digest(_DOCKER_IMAGE_COMBINED)}
    up = run_batch([Sample(n, (PROBES / f"{n}.s").read_text(), None, "SPECTRE_V1", prologue=prologue())
                    for n in names], None, timeout=300, batch="flag_fault_upstream")
    co = run_batch([Sample(n, (PROBES / f"{n}.s").read_text(), None, "SPECTRE_V1", prologue=prologue())
                    for n in names], "1", timeout=300, batch="flag_fault_combined")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    ok = True
    with OUT.open("w") as f:
        for n, ru, rc in zip(names, up, co):
            e = expected[n]
            row = {"probe": n, "expected_spectector": e["spectector"], "expected_x86": e["x86"],
                   "upstream": ru.verdict, "upstream_match": ru.verdict == e["spectector"],
                   "combined": rc.verdict, "combined_match": rc.verdict == e["combined"],
                   "upstream_reasons": ru.reasons, "combined_reasons": rc.reasons,
                   "upstream_version": ru.verifier_version, "combined_version": rc.verifier_version,
                   "image_digests": digests, "prologue": PRO_VERSION}
            ok &= row["upstream_match"]
            f.write(json.dumps(row) + "\n")
            print(f"{n:22s} x86 {e['x86']:5s} predicted {e['spectector']:5s} upstream {ru.verdict:8s} "
                  f"combined {rc.verdict}")
    print("ALL UPSTREAM AS PREDICTED" if ok else "SOME UPSTREAM VERDICTS DIFFER FROM PREDICTION")
    return 0


if __name__ == "__main__":
    sys.exit(main())
