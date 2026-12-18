"""FastSpec's released model on our pair sides (ticket 53; owner go-ahead 2026-12-18).

FastSpec (Tol et al., EuroS&P 2021) ships a TF1 BERT checkpoint
(`oracle/build/ext/fastspec/FastSpec/example/model.ckpt-3000`) and a scan pipeline
(`example/scan.sh`): objdump text -> `asm_parser` + `reducer` (vocabulary
`combined_reduced_vocab.v5.txt`) -> token windows of 50 with overlap 49 (`list2tsv`) ->
`run_classifier.py --do_predict` -> per-window confidence of label "1" (gadget).
We follow it exactly, with one fixed, documented deviation: the shipped config
(`bert_small_config_old.json`) says 3 encoder layers, the checkpoint holds 8
(`tf.train.list_variables`: layer_0..layer_7; every other shape matches the config:
hidden 64, intermediate 128, vocab 1302, 256 positions), so the config is used with
`num_hidden_layers = 8`. The head count (2) is not visible in the weights and is kept
from the config.

Per side: the AT&T text is assembled with GNU `as` (x86-64) inside the container,
disassembled with `objdump -d --no-show-raw-insn` and the address column stripped as
scan.sh does. Side score = the maximum window confidence (FastSpec flags a file by its
windows); the mean is recorded too. A side that does not assemble gets no score.

Runs FastSpec's own code only inside `tensorflow/tensorflow:1.15.5-py3` (linux/amd64),
with `--network none` and the FastSpec directory mounted read-only.

    python3 -m eval.verified.fastspec_score check      # reproduction check on FastSpec's own data
    python3 -m eval.verified.fastspec_score pairs      # all Spectre V1 pair sides of ticket 53

Writes eval/verified/fastspec/{check,pairs}_scores.jsonl.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

_HERE = Path(__file__).resolve()
ROOT = _HERE.parents[2] if len(_HERE.parents) > 2 else _HERE.parent
FS = ROOT / "oracle/build/ext/fastspec/FastSpec"
DATA = ROOT / "oracle/build/ext/fastspec_dataset/spectre_train"
OUT = Path(__file__).resolve().parent / "fastspec"
IMAGE = "tensorflow/tensorflow:1.15.5-py3"
WINDOW, OVERLAP = 50, 49


# --------------------------------------------------------------- inside the container
def inside(work):
    import csv
    import glob
    sys.path.insert(0, "/fs/example")
    from asm_parser import thread_parser
    from reducer import reduce_dataset
    W = Path(work)
    vocab = json.load(open("/fs/example/combined_reduced_vocab.v5.txt"))
    cfg = json.load(open("/fs/example/bert_small_config_old.json"))
    cfg["num_hidden_layers"] = 8
    json.dump(cfg, open(W / "config.json", "w"))
    rows, owner, status = [], [], {}
    offset = WINDOW - OVERLAP
    for src in sorted(glob.glob(str(W / "src" / "*.s")) + glob.glob(str(W / "src" / "*.o"))):
        sid = Path(src).stem
        obj, dis = W / "obj" / f"{sid}.o", W / "obj" / f"{sid}.dis"
        if src.endswith(".o"):
            subprocess.run(["cp", src, str(obj)])
            r = subprocess.CompletedProcess([], 0)
        else:
            r = subprocess.run(["as", "--64", "-o", str(obj), src], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           universal_newlines=True)
        if r.returncode:
            status[sid] = "does not assemble: " + r.stderr.strip().splitlines()[-1][:200]
            continue
        d = subprocess.run(f"objdump -d {obj} --no-show-raw-insn | perl -p -e 's/^\\s+(\\S+):\\t//;' > {dis}",
                           shell=True)
        toks = reduce_dataset(thread_parser("1", str(dis)), vocab)[0]
        n0 = len(rows)
        for i in range(len(toks) // offset + 1):         # list2tsv
            if i == len(toks) // offset:
                if len(toks[offset * i:]) > 10:
                    rows.append(" ".join(toks[offset * i:]))
            else:
                rows.append(" ".join(toks[offset * i:offset * i + WINDOW]))
        owner += [sid] * (len(rows) - n0)
        status[sid] = "ok" if len(rows) > n0 else "no window"
    with open(W / "test.tsv", "wt") as f:
        w = csv.writer(f, delimiter="\t")
        for t in rows:
            w.writerow(["0", t])
    r = subprocess.run([sys.executable, "/fs/run_classifier.py", "--task_name=assembly", "--do_predict=true",
                        f"--data_dir={W}", "--vocab_file=/fs/example/combined_reduced_vocab_format.v5.txt",
                        f"--bert_config_file={W}/config.json", "--init_checkpoint=/fs/example/model.ckpt-3000",
                        "--max_seq_length=256", "--predict_batch_size=512", f"--output_dir={W}/out"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if r.returncode:
        print(r.stderr[-3000:])
        raise SystemExit("run_classifier failed")
    conf = [float(l.split("\t")[1]) for l in open(W / "out" / "test_results.tsv") if l.strip()]
    assert len(conf) >= len(rows), (len(conf), len(rows))
    per = {}
    for sid, c in zip(owner, conf):
        per.setdefault(sid, []).append(c)
    with open(W / "scores.jsonl", "w") as f:
        for sid, st in sorted(status.items()):
            cs = per.get(sid, [])
            f.write(json.dumps({"id": sid, "status": st, "n_windows": len(cs),
                                "max": max(cs) if cs else None,
                                "mean": sum(cs) / len(cs) if cs else None}) + "\n")


# --------------------------------------------------------------- host side
def run_container(work):
    cmd = ["docker", "run", "--rm", "--platform", "linux/amd64", "--network", "none",
           "-v", f"{FS}:/fs:ro", "-v", f"{work}:/w", "-v", f"{Path(__file__).resolve()}:/drv.py:ro",
           IMAGE, "python", "/drv.py", "--inside", "/w"]
    subprocess.run(cmd, check=True)
    return [json.loads(l) for l in open(work / "scores.jsonl")]


def prep(work, items):
    for d in ("src", "obj", "out"):
        (work / d).mkdir(parents=True, exist_ok=True)
    for sid, text in items.items():
        (work / "src" / f"{sid}.s").write_text(text)


_OBJDUMP_TARGET = re.compile(r"\b0x[0-9a-f]+\s+<([^>+]+)(?:\+0x[0-9a-f]+)?>")


def side_text(seq):
    """Assembly text for one pair side.

    Hardware sides are stored as objdump lines, so branches read `jns 0x63 <.bb_0.1>`
    and gas cannot resolve the address. Rewrite each such target to its symbol and
    define any symbol the side does not define as an empty label at the end (no bytes).
    FastSpec reads the disassembly back, so only the target spelling changes.
    """
    lines, used = [], []
    for ln in seq:
        m = _OBJDUMP_TARGET.search(ln)
        if m:
            name = m.group(1).strip()
            ln = ln[:m.start()] + name + ln[m.end():]
            used.append(name)
        lines.append(ln)
    defined = {ln.strip()[:-1] for ln in lines if ln.strip().endswith(":")}
    for name in dict.fromkeys(used):
        if name not in defined:
            lines.append(f"{name}:")
    return ".text\n" + "\n".join(lines) + "\n"


def check():
    import glob
    work = OUT / "work_check"
    items = {}
    for p in sorted(glob.glob(str(DATA / "*.s")))[:60]:
        items["gadget_" + Path(p).stem.replace(".", "_")] = Path(p).read_text()
    prep(work, items)
    # FastSpec's own benign example object (OpenSSL libcrypto ex_data.o), disassembled as is
    import shutil
    shutil.copy(FS / "example/libcrypto-lib-ex_data.o", work / "src" / "benign_libcrypto_ex_data.o")
    rows = run_container(work)
    OUT.mkdir(exist_ok=True)
    with open(OUT / "check_scores.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    for r in rows:
        if r["id"].startswith("benign"):
            print("benign libcrypto:", r)
    ok = [r for r in rows if r["max"] is not None and r["id"].startswith("gadget")]
    import statistics as S
    print(f"gadgets: {len(ok)} of {len(rows)} scored; max-window conf median {S.median(r['max'] for r in ok):.3f}, "
          f"share >= 0.5: {sum(r['max'] >= 0.5 for r in ok) / len(ok):.2f}; mean-window median "
          f"{S.median(r['mean'] for r in ok):.3f}")


def pairs():
    from oracle.audit import sources as S
    from eval.verified.detectors import PAIR_FILES
    ps = S.load_pairs(PAIR_FILES)
    items = {}
    for p in ps:
        for s in ("leak", "safe"):
            items.setdefault(p[f"{s}_key"], side_text(p[f"{s}_seq"]))
    # Reuse scores already made for sides whose text this front end leaves unchanged
    # (only the objdump-style branch targets of the hardware sides are rewritten).
    old_path = OUT / "pairs_scores.jsonl"
    old = {}
    if old_path.exists():
        old = {r["id"]: r for r in map(json.loads, open(old_path))}
    keep = {k: old[k] for k in items if k in old and old[k]["status"] == "ok"}
    todo = {k: t for k, t in items.items() if k not in keep}
    rows = list(keep.values())
    if todo:
        work = OUT / "work_pairs_redo"
        prep(work, todo)
        rows += run_container(work)
    with open(old_path, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    import collections
    print(collections.Counter(r["status"].split(":")[0] for r in rows))


if __name__ == "__main__":
    if sys.argv[1] == "--inside":
        inside(sys.argv[2])
    else:
        {"check": check, "pairs": pairs}[sys.argv[1]]()
