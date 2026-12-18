"""Planted-pointer lift, x sensitivity (prereg amendment 2026-12-17 (second), item 5).

Post hoc and exploratory. The committed lift (lift.py, pointer-lift@1) tried only
x in XS = (16, 272, 1040). This re-runs the transmit search with every 8-byte-aligned
x from 16 to 2040 over the same programs as the committed injected lift, and runs the
full lift (alphabet, training inputs, abstain rules) only for programs whose transmit
(x, mode, index, kind) differs from the narrow search. Nothing in lift.py is changed
globally: the wide xs are passed explicitly.

    python3 -m oracle.harness.pointer.lift_sensitivity --workers 8
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import sys
from pathlib import Path

from oracle.archleak import tainted as T
from oracle.harness.pointer import lift as L

WIDE_XS = tuple(range(16, 2041, 8))
RES = Path(__file__).resolve().parent / "results"
COMMITTED = RES / "injected_lift.jsonl"
ROUND4 = RES / "run_261217_152924" / "programs.jsonl"


def _tx(found):
    if not found:
        return None
    x, mode, i, kind = found
    return {"x": x, "mode": mode, "transmit_index": i, "transmit_kind": kind}


def _job(rec: dict) -> dict:
    out = {"key": rec["key"], "program": rec["program"]}
    code, err = T.assemble((T.ROOT / rec["program"]).read_text())
    if code is None:
        return {**out, "assembles": False, "narrow": None, "wide": None, "full_wide": None}
    narrow = _tx(L.find_transmit(code, L.XS))
    wide = _tx(L.find_transmit(code, WIDE_XS))
    full = None
    if wide != narrow:
        full = L.lift_code(code, WIDE_XS)
        full = {k: full[k] for k in ("status", "reason", "x", "mode", "transmit_kind", "transmit_index",
                                     "lift_broken", "K", "spread", "needs_page0") if k in full}
    return {**out, "assembles": True, "narrow": narrow, "wide": wide, "full_wide": full}


def _status(r):
    if r["status"] == "wrappable":
        return "wrappable"
    return "abstain: " + _reason(r["reason"])


def _reason(s: str) -> str:
    if s.startswith("does not assemble"):
        return "does not assemble"
    if s.startswith("assembles only as Intel APX"):
        return "assembles only as Intel APX"
    return s


def report(rows: list[dict], committed: dict, round4: dict) -> str:
    n = len(rows)
    new_status = {}
    for r in rows:
        c = committed[r["key"]]
        new_status[r["key"]] = _status(r["full_wide"]) if r["full_wide"] else _status(c)
    changed_tx = [r for r in rows if r["assembles"] and r["wide"] != r["narrow"]]
    narrow_drift = [r for r in rows if r["assembles"] and r["narrow"] != (
        {k: committed[r["key"]].get(k) for k in ("x", "mode", "transmit_index", "transmit_kind")}
        if committed[r["key"]].get("x") is not None else None)]
    st_old = collections.Counter("wrappable" if committed[r["key"]]["status"] == "wrappable" else "abstain"
                                 for r in rows)
    st_new = collections.Counter("wrappable" if new_status[r["key"]] == "wrappable" else "abstain" for r in rows)
    trans = collections.Counter(
        ("wrappable" if committed[r["key"]]["status"] == "wrappable" else "abstain",
         "wrappable" if new_status[r["key"]] == "wrappable" else "abstain") for r in rows)
    gained = [r for r in changed_tx if r["narrow"] is None]
    earlier = [r for r in changed_tx if r["narrow"] and r["wide"]["x"] < r["narrow"]["x"]]
    same_x_diff = [r for r in changed_tx if r["narrow"] and r["wide"]["x"] == r["narrow"]["x"]]
    kind_ch = [r for r in changed_tx if r["narrow"] and r["wide"]["transmit_kind"] != r["narrow"]["transmit_kind"]]
    mode_ch = [r for r in changed_tx if r["narrow"] and r["wide"]["mode"] != r["narrow"]["mode"]]
    gained_kind = collections.Counter(r["wide"]["transmit_kind"] for r in gained)
    wx_gained = collections.Counter(r["wide"]["x"] for r in gained)
    wx_earlier = collections.Counter((r["narrow"]["x"], r["wide"]["x"]) for r in earlier)

    reasons_old = collections.Counter(_status(committed[r["key"]]) for r in rows)
    reasons_new = collections.Counter(new_status.values())

    L_ = []
    w = L_.append
    w("# Planted-pointer lift: x sensitivity (post hoc, exploratory)\n")
    w("Prereg amendment 2026-12-17 (second), item 5. The committed lift (`lift.py`, "
      f"`{L.VERSION}`) tried x in {list(L.XS)}; this re-runs its transmit search with every "
      f"8-byte-aligned x from 16 to 2040 ({len(WIDE_XS)} values), word mode before byte mode at each x, "
      "first hit wins, over the same programs as `injected_lift.jsonl`. The full lift (training inputs, "
      "abstain rules, alphabet) is re-run only where the wide transmit differs from the narrow one; "
      "elsewhere the committed result stands (the lift is deterministic given the transmit). "
      "Mac only (Unicorn), no hardware rerun. Not a replacement for round 4's result.\n")
    w(f"Programs: {n} ({sum(r['assembles'] for r in rows)} assemble). "
      f"Narrow search re-run on the current code reproduces the committed transmit for "
      f"{sum(r['assembles'] for r in rows) - len(narrow_drift)} of {sum(r['assembles'] for r in rows)} "
      f"assembling programs ({len(narrow_drift)} differ).\n")
    w("## Transmit changes\n")
    w("| change | programs |\n|---|---:|")
    w(f"| transmit differs (x, mode, index or kind) | {len(changed_tx)} |")
    w(f"| no transmit at {list(L.XS)}, transmit found at another x | {len(gained)} |")
    w(f"| transmit found at an earlier x | {len(earlier)} |")
    w(f"| same x, different transmit | {len(same_x_diff)} |")
    w(f"| transmit kind changes (among programs that had one) | {len(kind_ch)} |")
    w(f"| mode changes (among programs that had one) | {len(mode_ch)} |")
    w(f"| had a transmit, none under wide x | {sum(1 for r in changed_tx if r['wide'] is None)} |")
    only_x = [r for r in earlier if all(r["wide"][k] == r["narrow"][k]
                                        for k in ("mode", "transmit_index", "transmit_kind"))]
    w(f"| earlier x, same mode, kind and transmit trace index | {len(only_x)} |")
    p0 = [r for r in changed_tx if r["full_wide"] and r["full_wide"]["status"] == "wrappable"
          and committed[r["key"]]["status"] == "wrappable"
          and r["full_wide"].get("needs_page0") != committed[r["key"]].get("needs_page0")]
    w(f"| wrappable both ways, needs_page0 changes | {len(p0)} |\n")
    if gained:
        w(f"Newly found transmits by kind: {dict(gained_kind)}; by x (top 10): "
          f"{dict(wx_gained.most_common(10))}.\n")
    if earlier:
        w(f"Earlier x (committed x -> wide x, top 10): "
          f"{ {f'{a}->{b}': c for (a, b), c in wx_earlier.most_common(10)} }.\n")
    w("## Status (wrappable vs abstain)\n")
    w("| committed -> wide | programs |\n|---|---:|")
    for k in [("wrappable", "wrappable"), ("abstain", "abstain"), ("abstain", "wrappable"), ("wrappable", "abstain")]:
        w(f"| {k[0]} -> {k[1]} | {trans.get(k, 0)} |")
    w(f"\nWrappable: committed {st_old['wrappable']}, wide {st_new['wrappable']}.\n")
    status_ch = [r for r in rows if new_status[r["key"]] != _status(committed[r["key"]])]
    w(f"Programs whose status or abstain reason changes: {len(status_ch)}.\n")
    w("## Abstain reasons\n")
    w("| status / reason | committed | wide x |\n|---|---:|---:|")
    for k in sorted(set(reasons_old) | set(reasons_new), key=lambda k: -reasons_old.get(k, 0)):
        w(f"| {k} | {reasons_old.get(k, 0)} | {reasons_new.get(k, 0)} |")
    w("")

    # round 4 implication
    w("## Round 4 implication\n")
    safe = [k for k, v in round4.items() if v["verdict"] == "safe"]
    by_key = {r["key"]: r for r in rows}
    s_rows = [by_key[k] for k in safe if k in by_key]
    s_ch = [r for r in s_rows if r["wide"] != r["narrow"]]
    s_earlier = [r for r in s_ch if r["wide"] and r["narrow"] and r["wide"]["x"] < r["narrow"]["x"]]
    s_samex = [r for r in s_ch if r["wide"] and r["narrow"] and r["wide"]["x"] == r["narrow"]["x"]]
    s_kind = [r for r in s_ch if r["wide"] and r["narrow"] and r["wide"]["transmit_kind"] != r["narrow"]["transmit_kind"]]
    s_unwrap = [r for r in s_ch if r["full_wide"] and r["full_wide"]["status"] != "wrappable"]
    verd = collections.Counter(v["verdict"] for v in round4.values())
    w(f"Round 4 program verdicts (run_261217_152924): {dict(verd)}.\n")
    w(f"Round-4 harness `safe` programs: {len(safe)} ({len(s_rows)} in the lift set). "
      f"Under wide x, {len(s_ch)} would get a different transmit: {len(s_earlier)} at an earlier x, "
      f"{len(s_samex)} at the same x; {len(s_kind)} change transmit kind; "
      f"{len(s_unwrap)} would no longer be wrappable.\n")
    if s_ch:
        w("| key | committed (x, mode, kind, index) | wide (x, mode, kind, index) | wide status |\n|---|---|---|---|")
        for r in s_ch:
            f = lambda t: "none" if t is None else f"{t['x']}, {t['mode']}, {t['transmit_kind']}, {t['transmit_index']}"
            st = r["full_wide"]["status"] if r["full_wide"] else ""
            if r["full_wide"] and "needs_page0" in r["full_wide"]:
                st += f", K {r['full_wide']['K']}, needs_page0 {r['full_wide']['needs_page0']}"
            if r["full_wide"] and r["full_wide"].get("reason"):
                st += f" ({r['full_wide']['reason'][:50]})"
            w(f"| {r['key'][:12]} | {f(r['narrow'])} | {f(r['wide'])} | {st} |")
        w("")
    for v in ("leak", "flaky", "broken"):
        ks = [k for k, x in round4.items() if x["verdict"] == v and k in by_key]
        ch = [k for k in ks if by_key[k]["wide"] != by_key[k]["narrow"]]
        w(f"- round-4 `{v}` programs with a different wide transmit: {len(ch)} of {len(ks)}")
    w("")
    return "\n".join(L_)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default=str(RES / "lift_wide_x.jsonl"))
    ap.add_argument("--md", default=str(RES / "lift_wide_x.md"))
    ap.add_argument("--report-only", action="store_true")
    a = ap.parse_args(argv)
    committed_rows = [json.loads(l) for l in open(COMMITTED)]
    committed = {r["key"]: r for r in committed_rows}
    if not a.report_only:
        with open(a.out, "w") as f, cf.ProcessPoolExecutor(a.workers) as ex:
            for i, r in enumerate(ex.map(_job, committed_rows, chunksize=8)):
                f.write(json.dumps(r) + "\n")
                if i % 500 == 0:
                    print(f"{i}/{len(committed_rows)}", file=sys.stderr, flush=True)
    rows = [json.loads(l) for l in open(a.out)]
    round4 = {}
    for l in open(ROUND4):
        r = json.loads(l)
        round4[r["key"]] = r
    Path(a.md).write_text(report(rows, committed, round4))
    print(Path(a.md).read_text())


if __name__ == "__main__":
    main()
