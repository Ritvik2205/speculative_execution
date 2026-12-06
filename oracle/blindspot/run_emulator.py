"""Speculative emulator (oracle/spec_emulator.py) on the conformance suite, for the blind-spot matrix.

The emulator seeds every register with its sandbox base and has no symbol layout, so
RIP-relative globals in a victim(x) sample do not point at array1/array2/secret. Its
verdicts here test its predictions, not the samples. It was already killed by its own
validation (oracle/spec_emulator_validation.md).

    python3 -m oracle.blindspot.run_emulator [suite|revizor]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "oracle"))
from spec_emulator import SpeculativeEmulator  # noqa: E402

def suite():
    m = json.loads((ROOT / "oracle/conformance/manifest.json").read_text())["samples"]
    se = SpeculativeEmulator("x86_64")
    rows = []
    for x in m:
        instrs = [l for l in (ROOT / "oracle/conformance" / x["file"]).read_text().splitlines() if l.strip()]
        try:
            r = se.check(instrs, n_pairs=4)
        except Exception as e:  # noqa: BLE001
            r = {"verdict": "unrunnable", "reason": f"{type(e).__name__}: {e}"[:200]}
        rows.append({"id": x["id"], "class": x["class"], "expected": x["expected"], "verdict": r["verdict"],
                     "reason": r.get("reason", ""), "caveat": "no symbol layout"})
        print(x["id"], r["verdict"], r.get("reason", "")[:80], flush=True)
    out = ROOT / "oracle/blindspot/results/conformance_emulator.jsonl"
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))


def revizor_programs():
    """Same call as oracle/validate_spec_emulator.py (Intel syntax, contract mode = Revizor's framing)."""
    from validate_spec_emulator import load_program
    se_i = SpeculativeEmulator("x86_64", intel_syntax=True)
    arch = Path("~/specexec-archive/i5").expanduser()
    cs = json.loads((ROOT / "oracle/controls/controls.json").read_text())["controls"]
    out = []
    for c in cs:
        if not c["id"].startswith("revizor/"):
            continue
        p = arch / c["location"]["path"]
        rs = {}
        for mode in ("contract", "secret"):
            try:
                r = se_i.check(load_program(p), n_pairs=4, mode=mode)
            except Exception as e:  # noqa: BLE001
                r = {"verdict": "unrunnable", "reason": f"{type(e).__name__}: {e}"[:200]}
            rs[mode] = {"verdict": r["verdict"], "reason": r.get("reason", "")}
        out.append({"id": c["id"], "class": c["class"], "expected": c["expected"], **rs})
        print(c["id"], rs["contract"]["verdict"], rs["secret"]["verdict"], flush=True)
    (ROOT / "oracle/blindspot/results/revizor_emulator.jsonl").write_text(
        "".join(json.dumps(r) + "\n" for r in out))


if __name__ == "__main__":
    {"suite": suite, "revizor": revizor_programs}[sys.argv[1] if len(sys.argv) > 1 else "suite"]()
