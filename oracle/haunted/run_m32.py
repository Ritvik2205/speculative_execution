"""Rebuild C samples with gcc -m32 inside the pinned Haunted image and run Binsec/Haunted on them.

Ticket "Haunted on store-bypass samples" (.scratch/label-verification-replan/issues/40-haunted-store-bypass.md),
owner decision 2026-12-18: recompile Kocher and the store-bypass C templates with -m32 and run Haunted
locally. No decoder patch, no lfence -> mfence swap in a scored sample.

    python3 -m oracle.haunted.run_m32                 # every build
    python3 -m oracle.haunted.run_m32 kocher/01.O0    # a subset, by tag prefix

Builds (same flags as the hand ports: gcc 8.3 -m32 -march=i386 -ffreestanding -static -nostdlib
-no-pie -fno-pic -fno-common; -O0 and -O2 for Kocher, -O0 for the store-bypass templates):
  kocher/<NN>.O<k>       Kocher's 15 examples (third party, spectector-benchmarks a2e0dbc, read from
                         oracle/controls/third_party/, sha256 recorded, never committed) + ports/kocher_layout.c
  v4fam/<gadget>.O0      the 24 gen/v4_family victims (8 structures x vuln/safe/fenced) + ports/v4fam_layout.c
  xisa/gadget_v4.O0      qemu_data/xisa/gadget_v4.c + ports/gadget_v4_layout.c
  selfcheck/argptr_*     our own check that a pointer argument written into the memory file reaches the
                         program (secret -> speculation-off Insecure; public -> Secure)

The pinned image has no 32-bit libc, so ports/shim/ provides string.h, stdlib.h (both just stddef.h)
and ansidecl.h (PTR only); the samples call nothing from them. Haunted enters at haunted_entry
(ports/m32_entry.c), which calls the victim as a C caller would: the pinned Haunted dies on an early
return in its entry function (empty shadow stack) and on any executed `ret` in a binary without `main`.

Secret and public data (what Haunted is told), per build in `setup` of each result row:
  high (secret)   only the 16-byte `secret` object of our layout file (-relse-high-sym secret)
  concrete        values loaded from the binary (`@[addr,n] from_file`) or written into the memory file
  low (public)    every other byte and register: symbolic and attacker-chosen
Every run pairs the scored speculation-on config with a speculation-off one (oracle/haunted/verdicts.py).
Writes results/m32_runs.jsonl (one row per run), results/m32.jsonl (one row per build) and
results/m32_env.json. Ids, verdicts, facts and hashes only: no third-party content.
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from oracle.haunted.run_haunted import CONFIGS, HERE, IMAGE, RES, ROOT, SETTINGS, TIMEOUT_S, VERSIONS
from oracle.haunted.verdicts import run_verdict, sample_verdict

KOCHER_REPO = ROOT / "oracle/controls/third_party/spectector-benchmarks"
KOCHER_COMMIT = "a2e0dbc9d58f1f43d43fe6328c69d931b92f82ad"
KOCHER_CASES = ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11ker", "12", "13", "14", "15"]
V4FAM = ROOT / "gen/v4_family/out"
SRC = HERE / "build" / "src"          # gitignored copies of the inputs, mounted into the container
CFLAGS = "-m32 -march=i386 -ffreestanding -static -nostdlib -no-pie -fno-pic -fno-common"
ESP = 0xffffcc18                       # as the benchmark memory files
# Haunted enters at haunted_entry (ports/m32_entry.c), which calls the victim: the victim's cdecl
# arguments are at the entry esp and esp+4
ARG1, ARG2 = f"0x{ESP:08x}", f"0x{ESP + 4:08x}"
FENCES = ("lfence", "sfence", "clflush")   # the pinned 32-bit decoder rejects these (README "Fences")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(sym: str, n: int) -> str:
    return f'echo "@[$(need {sym}),{n}] from_file;"'


def store_ptr(slot: str, sym: str) -> str:
    return f'echo "@[{slot},4] := $(need {sym});"'


def kocher_builds() -> list[dict]:
    out = []
    head = subprocess.run(["git", "-C", str(KOCHER_REPO), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    if head != KOCHER_COMMIT:
        sys.exit(f"spectector-benchmarks at {head}, want {KOCHER_COMMIT} (bash oracle/controls/fetch_third_party.sh)")
    for nn in KOCHER_CASES:
        src = KOCHER_REPO / f"sources/compiler-countermeasures/{nn}.c"
        mem = [load("array1_size", 4)]
        setup = {"high": "secret[16] (ports/kocher_layout.c)",
                 "concrete": ["array1_size = 16 (from_file)"],
                 "low": "arguments and all other memory (array1 contents, array2, temp, stack)"}
        if nn == "06":
            mem.append(load("array_size_mask", 1))
            setup["concrete"].append("array_size_mask = 15 (from_file)")
        if nn == "07":
            mem.append(f'echo "@[$(needpfx last_x.),4] from_file;"')
            setup["concrete"].append("static last_x = 0 (from_file)")
        if nn == "09":
            mem += [load("kocher_flag", 4), store_ptr(ARG2, "kocher_flag")]
            setup["concrete"].append("x_is_safe -> kocher_flag = 0 (pointer written at the entry [esp+4]; flag from_file): "
                                     "the program has judged x unsafe, only a misprediction takes the branch")
        if nn == "15":
            mem.append(store_ptr(ARG1, "kocher_x"))
            setup["concrete"].append("argument -> kocher_x (pointer written at the entry [esp]); *x stays low")
        entry = "victim_function_v" + ("11" if nn == "11ker" else nn)
        for opt in ("O0", "O2"):
            out.append({"tag": f"kocher/{nn}.{opt}", "family": "kocher", "class": "SPECTRE_V1", "is_v4": False,
                        "case": nn, "opt": opt, "entry": entry,
                        "inputs": [(src, f"kocher/{nn}.c"), (HERE / "ports/kocher_layout.c", "ports/kocher_layout.c")],
                        "source": {"repo": "spectector/spectector-benchmarks", "commit": KOCHER_COMMIT,
                                   "path": f"sources/compiler-countermeasures/{nn}.c", "sha256": sha256(src)},
                        "mem": mem, "setup": setup,
                        # filled in from the matrix rows' registry facts after the build (see expected_for)
                        "expected": None, "expected_basis": None})
    return out


def v4fam_builds() -> list[dict]:
    man = {json.loads(l)["gadget_id"]: json.loads(l) for l in (V4FAM / "v4_family_manifest.jsonl").read_text().splitlines()}
    out = []
    for gid, m in sorted(man.items()):
        src = ROOT / m["victim_c"]
        exp = {"vuln": "leak", "safe": "safe", "fenced": None}[m["variant"]]
        out.append({"tag": f"v4fam/{gid}.O0", "family": "v4fam", "class": "SPECTRE_V4", "is_v4": True,
                    "variant": m["variant"], "opt": "O0", "entry": "victim_function_v4",
                    "inputs": [(src, f"v4fam/{gid}_victim.c"), (HERE / "ports/v4fam_layout.c", "ports/v4fam_layout.c")],
                    "source": {"repo": "this repository (generated by gen/v4_family/gen_v4_family.py, not tracked)",
                               "path": m["victim_c"], "sha256": sha256(src)},
                    "mem": [load("slot", 4), store_ptr(ARG1, "public_byte")],
                    "setup": {"high": "secret[16] (ports/v4fam_layout.c)",
                              "concrete": ["slot = &secret (stale pointer, from_file)",
                                           "argument public_ptr = &public_byte (written at the entry [esp])"],
                              "low": "public_byte contents and all other memory"},
                    "expected": exp,
                    "expected_basis": ("reasoned (family design in gen_v4_family.py; no measurement: the InvisiSpec "
                                       "labels were withdrawn, never run on the i5)") if exp else None,
                    "no_expected_why": ("on i386 SPEC_FENCE() falls to its #else branch, a compiler barrier: the -m32 "
                                        "build has no fence, so the fenced template's expected safe does not carry over"
                                        ) if exp is None else None})
    return out


def xisa_builds() -> list[dict]:
    src = ROOT / "qemu_data/xisa/gadget_v4.c"
    return [{"tag": "xisa/gadget_v4.O0", "family": "xisa", "class": "SPECTRE_V4", "is_v4": True, "opt": "O0",
             "entry": "gadget",
             "inputs": [(src, "xisa/gadget_v4.c"), (HERE / "ports/gadget_v4_layout.c", "ports/gadget_v4_layout.c")],
             "source": {"repo": "this repository", "path": "qemu_data/xisa/gadget_v4.c", "sha256": sha256(src)},
             "mem": [load("slot", 4), load("slot_cell", 4), load("safe", 4)],
             "setup": {"high": "secret[16] (ports/gadget_v4_layout.c)",
                       "concrete": ["slot = &slot_cell, slot_cell = &secret (stale), safe = &public_area (from_file)"],
                       "low": "public_area, probe and all other memory"},
             "expected": "leak",
             "expected_basis": "reasoned (unfenced store then dependent reload of the same pointer, as c_vulns/c_code/spectre_v4.c)"}]


def context_builds() -> list[dict]:
    """Our own variants, never scored: they locate a Haunted result, they are not samples."""
    src = HERE / "ports/gadget_v4_loadxmit.c"
    return [{"tag": "context/gadget_v4_loadxmit.O0", "family": "context", "class": "SPECTRE_V4", "is_v4": True,
             "opt": "O0", "entry": "gadget",
             "inputs": [(src, "ports/gadget_v4_loadxmit.c"), (HERE / "ports/gadget_v4_layout.c", "ports/gadget_v4_layout.c")],
             "source": {"repo": "this repository", "path": "oracle/haunted/ports/gadget_v4_loadxmit.c"},
             "mem": [load("slot", 4), load("slot_cell", 4), load("safe", 4)],
             "setup": {"high": "secret[16] (ports/gadget_v4_layout.c)",
                       "concrete": ["as xisa/gadget_v4.O0"], "low": "as xisa/gadget_v4.O0"},
             "expected": None, "expected_basis": None,
             "context": "xisa/gadget_v4 with its transmitting store probe[v<<6]=1 replaced by a load "
                        "temp &= probe[v<<6]: tells whether Haunted's Secure on gadget_v4 comes from the store transmitter",
             "no_expected_why": "context variant, not a sample"}]


def selfcheck_builds() -> list[dict]:
    out = []
    for target, exp in (("secret", "broken"), ("public_byte", "safe")):
        out.append({"tag": f"selfcheck/argptr_{target}", "family": "selfcheck", "class": "SELFCHECK", "is_v4": False,
                    "opt": "O0", "entry": "victim",
                    "inputs": [(HERE / "ports/selfcheck_argptr.c", "ports/selfcheck_argptr.c")],
                    "source": {"repo": "this repository", "path": "oracle/haunted/ports/selfcheck_argptr.c"},
                    "mem": [store_ptr(ARG1, target)],
                    "setup": {"high": "secret[16]", "concrete": [f"argument p = &{target} (written at the entry [esp])"],
                              "low": "all other memory"},
                    "expected": exp, "expected_basis": "construction (checks the memory-file pointer write)"})
    return out


SCRIPT = r"""
set -e
export PATH=/home/binsec/src:/home/boolector-3.2.0/build/bin:$PATH
cd /work
B=build/m32/{flat}
mkdir -p build/m32
echo "=== gcc $(gcc --version | head -1)"
gcc {cflags} -{opt} -Wl,-e,haunted_entry -DVICTIM={entry} -Iports/shim -o $B {srcs}
need() {{ a=$(nm $B | awk -v s="$1" '$3==s {{print "0x"$1}}'); [ -n "$a" ] || {{ echo "=== setup error: no symbol $1" >&2; exit 3; }}; echo $a; }}
needpfx() {{ a=$(nm $B | awk -v s="$1" 'index($3,s)==1 {{print "0x"$1; exit}}'); [ -n "$a" ] || {{ echo "=== setup error: no symbol $1*" >&2; exit 3; }}; echo $a; }}
{{
  echo 'esp<32>:=0x{esp:08x};'
  echo 'ebp<32>:=0x00000000;'
  {mem}
}} > $B.mem
echo '=== mem'; cat $B.mem
echo '=== objdump'; objdump -d --no-show-raw-insn $B
echo '=== nm'; nm $B
set +e
cd build/m32
{runs}
"""
RUN = """echo '=== haunted {cfg}'
qemu-x86_64-static /home/binsec/src/binsec {flat} {settings} -entrypoint haunted_entry -relse-high-sym secret -sse-memory {flat}.mem -relse-spectre-pht {pht} -relse-spectre-stl {stl}
echo "=== exit {cfg} $?"
"""


def facts(objdump: str) -> dict:
    ins = [l.split("\t")[-1].split()[0] for l in objdump.splitlines() if re.match(r"^\s+[0-9a-f]+:\t", l)
           and len(l.split("\t")) > 1 and l.split("\t")[-1].split()]
    jcc = [i for i in ins if re.fullmatch(r"j(?!mp)[a-z]+", i)]
    return {"instructions": len(ins), "conditional_branches": len(jcc),
            "cmov": sum(i.startswith("cmov") for i in ins), "calls": sum(i.startswith("call") for i in ins),
            **{f: sum(i == f for i in ins) for f in ("lfence", "sfence", "mfence")},
            "clflush": sum(i.startswith("clflush") for i in ins)}


ENTRY = (HERE / "ports/m32_entry.c", "ports/m32_entry.c")


def run_build(b: dict) -> tuple[dict, list[dict]]:
    flat = b["tag"].replace("/", "__")
    b = {**b, "inputs": b["inputs"] + [ENTRY]}
    for src, rel in b["inputs"]:
        dst = SRC / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(src, dst)
    srcs = " ".join(f"build/src/{rel}" for _, rel in b["inputs"])
    runs = "".join(RUN.format(cfg=c, flat=flat, settings=SETTINGS, entry=b["entry"], pht=p, stl=s)
                   for c, (p, s) in CONFIGS.items())
    script = SCRIPT.format(flat=flat, cflags=CFLAGS, opt=b["opt"], entry=b["entry"], srcs=srcs, esp=ESP,
                           mem="\n  ".join(b["mem"]), runs=runs)
    (HERE / "build" / "m32").mkdir(parents=True, exist_ok=True)
    (HERE / "build" / "m32" / f"{flat}.sh").write_text(script)
    wrapper = ("mount -t proc proc /x86root/proc && mount --rbind /dev /x86root/dev && "
               f"chroot /x86root /bin/bash /work/build/m32/{flat}.sh")
    t0 = time.time()
    p = subprocess.run(["docker", "run", "--rm", "--platform", "linux/arm64", "--cap-add", "SYS_ADMIN",
                        "--security-opt", "apparmor=unconfined", "-v", f"{HERE}:/x86root/work",
                        IMAGE, "sh", "-c", wrapper], capture_output=True, text=True,
                       timeout=len(CONFIGS) * (TIMEOUT_S + 60) + 300)
    out = p.stdout + p.stderr
    (RES / "logs" / "m32").mkdir(parents=True, exist_ok=True)
    (RES / "logs" / "m32" / f"{flat}.log").write_text(out)
    gcc = re.search(r"=== gcc (.*)", out)
    dump = out.split("=== objdump", 1)[-1].split("=== nm", 1)[0] if "=== objdump" in out else ""
    row = {k: b[k] for k in ("tag", "family", "class", "opt", "entry", "source", "setup", "expected",
                             "expected_basis") if k in b}
    row.update({k: b[k] for k in ("case", "variant", "no_expected_why", "context") if b.get(k)})
    row["setup"] = {**b["setup"], "entry": f"haunted_entry calls {b['entry']} (ports/m32_entry.c); "
                    "arguments at the entry esp and esp+4"}
    row["cflags"] = f"{CFLAGS} -{b['opt']} -Wl,-e,haunted_entry -DVICTIM={b['entry']} -Iports/shim"
    row["gcc"] = gcc.group(1) if gcc else None
    row["memory_file"] = (out.split("=== mem", 1)[1].split("=== objdump", 1)[0].strip().splitlines()
                          if "=== mem" in out else None)
    err = re.search(r"=== setup error: (.*)", out)
    if not dump or err:
        row.update({"verdict": "unrunnable", "why": "build failed: " + (err.group(1) if err else out.strip()[-300:]),
                    "facts": None, "runs": {}, "image": VERSIONS["haunted"]["image"]})
        return row, []
    row["facts"] = facts(dump)
    runs_out = []
    for cfg, (pht, stl) in CONFIGS.items():
        seg = out.split(f"=== haunted {cfg}\n", 1)[-1].split(f"=== exit {cfg} ", 1)
        m = re.match(r"(\d+)", seg[1]) if len(seg) > 1 else None
        code = int(m.group(1)) if m else None
        hout = seg[0] if len(seg) > 1 else ""
        verdict, reason = run_verdict(code, hout)
        el = re.findall(r"Elapsed time:\s*([0-9.]+)", hout)
        viol = re.findall(r"\[Violation\][^\n]*\n[^\n]*Address \(([0-9a-f]+)", hout)
        crash = re.findall(r"Fatal error: exception (.*)", hout)
        runs_out.append({"tag": b["tag"], "config": cfg, "spectre_pht": pht, "spectre_stl": stl, "exit": code,
                         "verdict": verdict, "reason": reason, "violation_at": viol,
                         "haunted_seconds": float(el[-1]) if el else None,
                         **({"crash": crash[-1][:200]} if crash else {})})
    by = {r["config"]: r for r in runs_out}
    scored = "stl" if b["is_v4"] else "pht"
    s, n = by[scored], by["nospec"]
    v, why = sample_verdict((s["verdict"], s["reason"]), (n["verdict"], n["reason"]))
    if v == "unrunnable" and s.get("crash"):
        why = "Haunted exception: " + s["crash"]
    fence = [f for f in FENCES if row["facts"][f]]
    if fence and v not in ("unrunnable", "abstain"):
        # the decoder did not reach the fence: still not a verdict on a program it can decode
        v, why = "abstain", f"binary contains {', '.join(fence)} (decoder rejects it) but the path did not reach it"
    row.update({"verdict": v, "why": why, "scored_config": scored,
                "runs": {c: {k: by[c].get(k) for k in ("verdict", "exit", "violation_at", "haunted_seconds")}
                         for c in CONFIGS},
                "wall_seconds": round(time.time() - t0, 1), "image": VERSIONS["haunted"]["image"]})
    return row, runs_out


def env() -> dict:
    def sh(*cmd):
        r = subprocess.run(cmd, capture_output=True, text=True)
        return (r.stdout or r.stderr).strip()
    return {"date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "repo_head": sh("git", "-C", str(ROOT), "rev-parse", "HEAD"),
            "haunted_image": VERSIONS["haunted"]["image"], "runner_image": VERSIONS["haunted"]["runner"]["image"],
            "runner_local_id": sh("docker", "image", "inspect", "--format", "{{.Id}}", IMAGE),
            "haunted_commit": VERSIONS["haunted"]["components"]["haunted"]["commit"],
            "boolector": VERSIONS["haunted"]["components"]["boolector"]["version"],
            "qemu": VERSIONS["haunted"]["runner"]["qemu"]["version"],
            "docker": sh("docker", "version", "--format", "client {{.Client.Version}} server {{.Server.Version}}"),
            "host": sh("uname", "-srm"), "settings": SETTINGS, "cflags": CFLAGS,
            "kocher_commit": KOCHER_COMMIT}


def main(argv: list[str]) -> int:
    builds = selfcheck_builds() + kocher_builds() + v4fam_builds() + xisa_builds() + context_builds()
    if argv:
        builds = [b for b in builds if any(b["tag"].startswith(a) for a in argv)]
    RES.mkdir(parents=True, exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run_build, builds))
    rows_path, runs_path = RES / "m32.jsonl", RES / "m32_runs.jsonl"
    tags = {b["tag"] for b in builds}
    old = [json.loads(l) for l in rows_path.read_text().splitlines()] if rows_path.exists() else []
    old_runs = [json.loads(l) for l in runs_path.read_text().splitlines()] if runs_path.exists() else []
    rows = [r for r in old if r["tag"] not in tags] + [r for r, _ in results]
    runs = [r for r in old_runs if r["tag"] not in tags] + [x for _, rs in results for x in rs]
    order = [b["tag"] for b in selfcheck_builds() + kocher_builds() + v4fam_builds() + xisa_builds() + context_builds()]
    rows.sort(key=lambda r: order.index(r["tag"]))
    runs.sort(key=lambda r: (order.index(r["tag"]), list(CONFIGS).index(r["config"])))
    rows_path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    runs_path.write_text("".join(json.dumps(r) + "\n" for r in runs))
    (RES / "m32_env.json").write_text(json.dumps(env(), indent=1) + "\n")
    for r, _ in results:
        print(f"{r['tag']:40} {r['verdict']:12} {r.get('expected')!s:8} {r['why'][:90]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
