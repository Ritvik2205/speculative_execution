"""PROTOTYPE, throwaway. Summarises diag_aslr.sh: active fraction per arm, and for the ASLR arm
which address bits (rvzr_run, r14) separate active from inactive processes."""
import json
import sys

ACTIVE = 50
rs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
for arm in ("aslr", "noaslr"):
    x = [r for r in rs if r["program"] == arm]
    act = [r for r in x if r["calib_set_hits"][3] >= ACTIVE]
    print(f"{arm:<7} active {len(act)}/{len(x)}   set3 hits: {sorted(r['calib_set_hits'][3] for r in x)}")
    print(f"        distinct rvzr_run addrs: {len({r['addr_rvzr_run'] for r in x})}  distinct r14: {len({r['addr_r14'] for r in x})}")
x = [r for r in rs if r["program"] == "aslr"]
if x:
    print("\naslr arm: active vs address bit (bits 0-31), |P(active|bit=1) - P(active|bit=0)| >= 0.4 shown")
    for name in ("addr_rvzr_run", "addr_r14"):
        for b in range(32):
            one = [r for r in x if (r[name] >> b) & 1]
            zero = [r for r in x if not (r[name] >> b) & 1]
            if len(one) < 4 or len(zero) < 4:
                continue
            p1 = sum(r["calib_set_hits"][3] >= ACTIVE for r in one) / len(one)
            p0 = sum(r["calib_set_hits"][3] >= ACTIVE for r in zero) / len(zero)
            if abs(p1 - p0) >= 0.4:
                print(f"  {name} bit {b}: P(active|1)={p1:.2f} (n={len(one)})  P(active|0)={p0:.2f} (n={len(zero)})")
    print("\nper process (aslr): set3  rvzr_run  r14")
    for r in sorted(x, key=lambda r: -r["calib_set_hits"][3]):
        print(f"  {r['calib_set_hits'][3]:3}  {r['addr_rvzr_run']:#x}  {r['addr_r14']:#x}")
