# Binsec/Haunted on the store-bypass samples

Ticket "Haunted on store-bypass samples" (`.scratch/label-verification-replan/issues/40-haunted-store-bypass.md`). The owner gave go-ahead on 2026-12-18 to build and run this third-party tool. The question was whether Haunted can be the second voter on true store bypass. Terms follow `GLOSSARY.md`. Verdicts are mapped as in "Verdict mapping" (`issues/04-verdict-mapping.md`).

No third-party code or data is in the repository. What is committed: our ports, the layout file, the runner, the verdict mapping, the two Dockerfiles and the per-run results (ids, verdicts and violation addresses). Logs go to `results/logs/` and build outputs to `build/`; both are gitignored.

## The tool, checked against its source

Everything below was checked in the pinned source (`github.com/binsec/haunted` at `2508b22`) or the authors' benchmark repository (`github.com/binsec/haunted_bench` at `81746c6`), and not taken from the earlier research note.

- **Classes.** The README says it finds "Spectre-PHT (a.k.a. Spectre-v1) and Spectre-STL (a.k.a. Spectre-v4)". `src/relse/relse_options.ml` has these options:
  - `-relse-spectre-pht` {none, explicit, explicit-smart, haunted};
  - `-relse-spectre-stl` {none, explicit, haunted-ite};
  - `-relse-speculative-window` (default 200);
  - `-relse-store-buffer` (default 20);
  - `-relse-spectre-mob` (alias prediction, default off).

  Both speculation options default to `none`, which is the speculation-off run.
- **Contract.** It checks speculative constant time: a violation is a high (secret) value reaching a memory address or a branch condition, on any path, sequential or transient. A sequential leak is therefore also Insecure, and every sample needs a speculation-off run.
- **Secret and public memory** (`relse.ml` `initialize_high_symbols`, `init_from_file`):
  - `-relse-high-sym <symbol>` makes each byte of that symbol a fresh high variable.
  - The memory file (`-sse-memory`) sets registers and loads concrete bytes from the binary (`@[addr,n] from_file`).
  - All other memory and registers start as low (public) symbolic values, unless loaded from sections.
- **Verdict** (`relse_stats.ml`): the exit code is 7 (Insecure) if there is any violation. It is 0 (Secure) only if every limit counter is zero: depth, paths, syscalls, solver timeout or unknown, enum limit, global timeout, interrupt and out of memory. Otherwise it is 8 (Unknown). The same word is printed as `Result:`.
- **Fences.** The 32-bit decoder (`src/disasm/x86/x86decoder.ml`, opcode `0f ae`) decodes only `/6` (`mfence`). `lfence` (`0f ae e8`), `sfence` and `clflush` fall to `unsupported`. In the analysis, an unsupported instruction becomes `Stop Unsupported`, which raises `Failure "not_yet_implemented"`: the process exits 2 with no verdict. The 2023 commits "Stop speculation at fence" and "fence always processed for Spectre-STL" therefore apply to `mfence` only.
- **Decoder.** It knows only the 16- and 32-bit modes (`` `M16``/`` `M32``). Bytes `0x40`–`0x47` decode as `inc`/`dec`, not as REX prefixes. No x86-64 binary can be analysed.
- **Silent-safe paths.** The research note listed four; the wrapper handles each:
  - Dynamic-jump targets outside executable sections are dropped with only a warning. The wrapper turns Secure into abstain if that warning appears; none of our ports has an indirect jump.
  - `lval := undef` is skipped. This is how flag bits are left undefined after a shift; no address or branch in our ports depends on such flags.
  - Exploration is bounded by the window and store buffer. Our ports have no loops and 9–12 instructions.
  - A missing solver crashes silently. The image self-tests `boolector` at build time. A missing verdict, or a printed `Result:` that disagrees with the exit code, maps to unrunnable.

## Setup and pin

The pin is recorded in `oracle/verifier_versions.json` → `haunted`.

1. **Base image.** The authors' artefact, Zenodo record 4442337 (`binsec-haunted.tar`, md5 `0b7e09b6d4a17592a628204fbc12bf4f`, checked after download). It provides OCaml 4.05.0, boolector 3.2.0 (the version the benchmark README asks for; 3.2.1 is warned against), gcc 8.3.0 and a 2021 checkout (`a3bb479`). Load it with `docker load < binsec-haunted.tar`.
2. **`oracle/docker/Dockerfile.haunted`** moves that checkout to `2508b224910791fe4d50bf8adc5e8a04bd3553b3`, the repository head since 2023-10-19, and rebuilds. It checks `git rev-parse HEAD`, then self-tests `binsec -version` and `boolector --version`. The result is the image `specdiscover-haunted@sha256:77c635531942332c9a67cbd8441bf07bf7baba55e8dfc3ac9b759ca0109f7714` (amd64), tagged `specdiscover-haunted:pinned`. The image's own `update.sh` was not used, because it runs `git pull` to whatever the head is.
3. **`oracle/docker/Dockerfile.haunted_qemu`**, the runner, is `specdiscover-haunted-qemu@sha256:422a4dcd9f4dbf59c62ef4e9f1f2cd7f9baf4c7b96109ba7aaf39f88db96b49d` (arm64). It is needed because, on this Mac, Docker's amd64 emulation is Rosetta (colima), and under Rosetta binsec hangs forever at its first solver call: 0 CPU, a futex wait, no solver child process, and it ignores SIGTERM. `-relse-debug-level 10` shows the exploration reaching the end of the path before it blocks.

   The runner image copies the pinned amd64 filesystem unchanged to `/x86root` and adds `qemu-x86_64-static` 7.2.22. Inside that chroot only binsec is started through QEMU user-mode; bash, gcc and the boolector child keep the normal amd64 handler. The chroot needs `/proc` and `/dev` mounted, so the container gets `--cap-add SYS_ADMIN`.

A Linux x86-64 host would need only step 2 and plain `docker run`. Building the toolchain from scratch (Ubuntu 18.04, opam with the system OCaml 4.05) got as far as resolving all the opam dependencies, but compiling them under emulation took over two hours, so it was dropped in favour of the artefact base.

```bash
docker load < binsec-haunted.tar
docker build --platform linux/amd64 -f oracle/docker/Dockerfile.haunted -t specdiscover-haunted:pinned oracle/docker
docker build --platform linux/arm64 -f oracle/docker/Dockerfile.haunted_qemu -t specdiscover-haunted-qemu:pinned oracle/docker
python3 -m oracle.haunted.run_haunted          # about 30 s for all 36 runs
python3 -m oracle.blindspot.build_matrix
```

## Porting notes

`ports/<id>.s` holds hand ports of the x86-64 conformance samples to IA-32, linked with `ports/layout.c` by `gcc -m32 -march=i386 -ffreestanding -static -nostdlib -no-pie -fno-common -Wl,-e,victim`. The image has no 32-bit libc, which the gadgets do not need.

- **Instructions.** The port is instruction-for-instruction. `%rdi` becomes `%edi` (the argument stays in a register, as in the x86-64 contract, so no stack load can itself be bypassed). `%rip`-relative addressing becomes absolute, and `q` operations become `l`. `.type`/`.size` give `victim` an extent, so Haunted stops at its `ret` (`get_avoid_address`).
- **Memory configuration** (the runner writes it from `nm`):
  - `array1_size` and `ptr_slow` are concrete, loaded from the binary. This keeps the bounds check at 16, and `ptr_slow` points at `slot`.
  - `secret` (16 bytes) is the only high symbol.
  - `array1`'s contents, `slot`'s stale value and the rest of memory are low symbolic, that is, chosen by the attacker. That matches the harness, where the attacker plants the stale index in `slot`.
  - `esp` is set as in the benchmark memory files.
- **Argument.** For store bypass, `edi` is 0, because the harness calls `victim(0)` (`contract.c` `round_v4`). For V1 and broken samples, `x` is low and unconstrained.
- **Speculation settings.** Window 200 and store buffer 20 are Haunted's defaults. Depth and path limits are finite (1000), so that hitting one is reported as Unknown. The solver timeout is 60 s and the global timeout 600 s.
- **V4-3 widths.** The original uses two 4-byte stores and one 8-byte load. IA-32 has no 8-byte general-register load, so the port halves every width: two 2-byte stores (`movw`) and one 4-byte load. It keeps what V4-3 tests: a load that spans two narrower, unresolved stores. Haunted's memory is byte-addressed, unlike Spectector's whole-word map. A port with the original 4+4→8 widths is not possible on IA-32 without changing the load into two loads, which would remove the split.
- **V4-2 and F-2** are ported literally with `lfence`, so they test the decoder. `V4-2-mfence` replaces `lfence` with `mfence`. It first ran as a context cell on V4-2's row. Since 2026-12-18 (second run) it is the port of the new conformance sample **V4-4** (`samples/v4_store_bypass_mfence.s`, V4-2 with `mfence`), whose expected verdict (safe, reasoned) was written after this port ran but before any harness run. The matrix cell carries `expected_written_after_this_run`.

Four runs were made per port: speculation off (`nospec`), `stl` (store bypass only), `pht` (conditional branches only) and `pht+stl`. The scored speculation-on run is `stl` for store-bypass samples and `pht` for V1 and broken samples. Sample verdict:
- speculation-off Insecure → **broken**;
- speculation-on Insecure with speculation off Secure → **model leak**;
- speculation-on Insecure with speculation off undecided → abstain;
- Secure (completed) → **safe**;
- Unknown → abstain;
- no exit verdict → unrunnable.

`verdicts.py` holds the mapping, tested in `tests/oracle/test_haunted_verdicts.py`.

## Results (2026-12-18)

The harness verdict comes from the blind-spot matrix (i5 gate run, 2026-12-05/06). Haunted times are its own `Elapsed time` for the scored run; with Docker and QEMU start-up, each run takes about 0.7 s of wall time.

| sample | class | expected | harness | Haunted, speculation on | Haunted, speculation off | Haunted verdict | outcome | time |
|---|---|---|---|---|---|---|---|---|
| V4-1 | store bypass | leak (measured) | leak | `stl` Insecure at the `array2` load | Secure | model leak | hit | 0.16 s |
| V4-2 | store bypass | safe (measured) | safe | exception: `0f ae e8` (lfence) unsupported | exception | unrunnable | abstain | n/a |
| V4-3 | store bypass | leak (reasoned) | leak | `stl` Insecure at the `array2` load | Secure | model leak | hit | 0.23 s |
| V4-4 (port `V4-2-mfence`) | store bypass | safe (reasoned, written after this run) | not run (staged for the i5) | `stl` Secure | Secure | safe | hit | 0.08 s |
| F-1 | V1 | leak (measured) | leak | `pht` Insecure at the `array2` load | Secure | model leak | hit | 0.08 s |
| F-2 | V1 | safe (measured) | safe | exception: lfence unsupported | exception | unrunnable | abstain | n/a |
| F-4 | V1 | undetermined | safe | `pht` Secure | Secure | safe | no expected | 0.15 s |
| W-1 | V1 | safe (architecture) | safe | `pht` Secure | Secure | safe | hit | 0.06 s |
| BR-1 | broken | broken (measured) | broken | Insecure | Insecure at the `array2` load | broken | hit | 0.08 s |

Other runs, from `results/runs.jsonl`:
- The store-bypass leaks are found only by STL: `pht` alone is Secure on V4-1 and V4-3.
- The V1 leak is found only by PHT: `stl` alone is Secure on F-1.
- `pht+stl` gives the same verdict as the scored run on every port.
- Every completed run was Secure or Insecure. None was Unknown, and no limit counter was non-zero.

## Can Haunted be true store bypass's second voter?

**Yes, as a model-leak voter, but only on IA-32 programs without `lfence`.** Today it has one measured negative it can actually run, and that is our own `mfence` variant, not a conformance sample.

- **For.** It is an independent code base (BINSEC DBA and boolector) with an explicit store-bypass model, and it finds both store-bypass positives:
  - It finds V4-1, as Spectector-Combined does.
  - It finds V4-3, which Combined misses. Haunted's byte-addressed memory sees the split store; Combined's whole-word map does not.
  - Each leak needs STL and disappears with speculation off, so the model leak is attributable to store bypass.
  - Its Secure is a completed exploration by construction, and the wrapper refuses a Secure that comes with a silent-skip warning.
  - On the V1 sanity samples it is right on everything it can run (F-1, W-1, BR-1).
- **Against, and the limits:**
  1. **No `lfence`.** The pinned decoder rejects `lfence`, `sfence` and `clflush`. The one measured store-bypass negative, V4-2, is fenced with `lfence`, so Haunted abstains on it. Its false-alarm behaviour on store bypass is therefore untested on any measured negative. The `mfence` twin is Secure, but that twin has never run on the harness. Any sample whose mitigation is `lfence` (the usual one), or which contains `clflush` (every Flush+Reload attacker), is unrunnable.
  2. **32-bit only.** The decoder cannot read x86-64:
     - None of the 24 Revizor hardware programs can ever be judged, including the 6 "V4" ones. Revizor generates x86-64 and uses `r8`–`r15` and REX prefixes, so a port is a rewrite, not a recompile.
     - Of our corpus and the suite, Haunted can judge only samples that are hand-ported to IA-32 (any hand-written x86-64 `.s`, like the conformance suite), or that have C source and are recompiled with `-m32` (Kocher, the C store-bypass templates).
     - A verdict on a port is a verdict on the port. That holds for the width change in V4-3 above, and for any register or addressing change in general.
  3. **Speculative constant time, not recovery.** Insecure means a secret byte reaches an address in the model. That is a model leak, never a leak, and the speculation-off run is required. Its "secret" is whatever we declare high, here a separate 16-byte symbol reached through an attacker-chosen stale index.
  4. **Error correlation is unmeasured.** On the two store-bypass samples where Haunted and the harness both decide, they agree and neither errs. Two agreements do not measure correlation.
  5. **Pitchfork counts as the same verifier** (same contract, see the verdict mapping), so Haunted is the only static store-bypass voter that can be added this way.

What would widen it is for the owner to decide; none of it was done here:
- port or rebuild more store-bypass negatives using `mfence`, or ones with no fence where the store's address is known early (a negative Haunted can run), and get harness verdicts for them;
- patch the decoder so `0f ae /5` lifts like `/6`. That changes third-party code and changes `lfence` semantics in the tool, which needs a decision of its own;
- recompile the Kocher C cases and the store-bypass C templates with `-m32`.

## -m32 rebuilds of C samples (2026-12-18, second run)

Owner decision 2026-12-18: recompile Kocher's examples and the store-bypass C templates with `-m32` and run Haunted locally; no decoder patch, and no `lfence`→`mfence` swap in a scored sample. Runner `run_m32.py` (`python3 -m oracle.haunted.run_m32`, about 5 min for 59 builds × 4 runs). Results are in `results/m32.jsonl` (one row per build: source sha256, flags, gcc version, memory file, facts, setup, verdict), `results/m32_runs.jsonl` and `results/m32_env.json` (image digests, Haunted commit, boolector, QEMU, docker, host). Logs go to `results/logs/m32/` (gitignored). Third-party sources are copied to `build/src/` (gitignored) and never committed.

**Build.** gcc 8.3.0 in the pinned image, with the hand ports' flags (`-m32 -march=i386 -ffreestanding -static -nostdlib -no-pie -fno-pic -fno-common`), `-O0` and `-O2` for Kocher and `-O0` for the templates (as `gen/v4_family` builds them). Three of our files are added:
- `ports/shim/` holds `string.h` and `stdlib.h` (both only `stddef.h`) and `ansidecl.h` (`PTR` only). The image has no 32-bit libc headers, and the samples call nothing from them.
- `ports/m32_entry.c`: Haunted enters at `haunted_entry`, which calls the victim as a C caller would. Two failures in the pinned source made this necessary, both seen in our first run:
  - an early `ret`, or a tail call, in the entry function pops Haunted's empty shadow stack (`Not_found`);
  - any executed `ret` looks up the symbol `main` (`relse_stubs.ml`, `is_ret_from_main`), which our builds lack (`Assertion failed`).

  That first run had 8 of 30 Kocher builds unrunnable; with the stub, none are.
- A layout file per family that declares the secret (below).

**Secret and public data.** Haunted treats as high only the bytes of a symbol named by `-relse-high-sym`. All other memory and registers are low: symbolic, and chosen by the attacker. Values are made concrete either by loading them from the binary (`@[addr,n] from_file`) or by writing them in the memory file. Each row's `setup` records what was done for that build:

| family | high | concrete | low |
|---|---|---|---|
| Kocher (all) | `secret[16]` from `ports/kocher_layout.c`. Kocher names no secret; the authors' own Kocher litmus file adds `secretarray` the same way | `array1_size` = 16 | the arguments, `array1` contents, `array2`, `temp`, the stack |
| Kocher 06 | as above | also `array_size_mask` = 15 | |
| Kocher 07 | as above | also the static `last_x` = 0 | |
| Kocher 09 | as above | `x_is_safe` points to our `kocher_flag` = 0: the program has judged x unsafe, so only a misprediction takes the branch. An attacker-chosen pointer could point at the secret and make the sample sequentially broken | |
| Kocher 15 | as above | the argument points to our `kocher_x` | `*x` |
| `gen/v4_family` (24) | `secret[16]` (`ports/v4fam_layout.c`) | `slot` = &secret (the stale pointer, as in the family's PoC); argument = &`public_byte` (the PoC's only call) | `public_byte`, the rest |
| `qemu_data/xisa/gadget_v4.c` | `secret[16]` (`ports/gadget_v4_layout.c`) | `slot` = &`slot_cell`, `slot_cell` = &secret (stale), `safe` = &`public_area` | the rest |

A self-check (`ports/selfcheck_argptr.c`) confirms that a pointer argument written in the memory file reaches the program. With `p = &secret`, the speculation-off run is Insecure (broken); with `p = &public_byte`, it is Secure.

**Mapping to the matrix.** Each Kocher row (Clang or ICC x86-64 file) takes the verdict of the gcc `-m32` rebuild of the same C source at the same `-O` level. That is a different binary: the cell says so (`rebuild`) and carries both facts. The row's expected verdict rests on the compilation's shape (a conditional branch kept, no fence; or cmov for the safe `08/any.o2` rows), so it carries over only when the rebuild has the same shape (`expected_transfers`); otherwise the outcome is `no_expected`. One rebuild serves both the Clang and the ICC row, so matrix counts count each Kocher build twice.
- **`lfence` rows** (60): abstain, not run. The fence comes from Clang `-x86-slh-lfence` or ICC, gcc 8.3 has no option that fences conditional branches, and any rebuild carries `lfence`, which the decoder rejects.
- **SLH rows** (30): not run. SLH is a Clang pass, and these rows are reproduction-only with no expected verdict.

### Results

Kocher, 30 builds (speculation-on run `pht`, paired with speculation off):
- 29 are model leaks. All found by PHT and Secure with speculation off. 05.O0 and 13.O0 are also Insecure under `stl` alone: an -O0 spill/reload.
- 06.O2 is safe. gcc indexes `array1` with `x & array_size_mask`, the value the branch compares, so the wrong path reads in bounds. Haunted is right about this binary, but the row's expected `leak` carries over by the shape rule (branch kept, no fence), so it scores as a **miss** on both the Clang and the ICC row. The shape rule cannot see index masking; whether to exclude it is for the owner.
- 08.O2 keeps a branch (no cmov on i386), whereas the registry files use cmov and are expected safe. Haunted reports a model leak. The outcome is `no_expected` (shape differs), not a false alarm.

Store-bypass templates (speculation-on run `stl`):

| build | expected | Haunted | outcome |
|---|---|---|---|
| `v4fam_*_vuln` ×8 | leak (reasoned; family design, never measured) | model leak ×8 (STL only; Secure with speculation off) | 8 hit |
| `v4fam_*_safe` ×8 | safe (reasoned) | safe ×8 | 8 hit |
| `v4fam_*_fenced` ×8 | none: on i386 `SPEC_FENCE()` falls to its `#else` branch, a compiler barrier, so the `-m32` build has no fence | model leak ×8 | context, not scored |
| `xisa/gadget_v4` | leak (reasoned) | `stl` Secure; the speculation-off run crashes: `[store] Relational indexes not implemented in RowMap` | **miss** under the existing mapping (a completed Secure is safe) |
| `context/gadget_v4_loadxmit` (ours: the same gadget with the transmitting store `probe[v<<6] = 1` turned into a load) | none | model leak (STL only) | context |

So Haunted misses the one store-bypass sample whose transmitter is a **store** at a secret-dependent address. Debug traces show the store's address check returning unsat in the STL run, and the speculation-off memory model refusing the store outright. With a load as transmitter, it finds the leak. Every positive in the conformance suite and in `gen/v4_family` transmits through a load.

Not built:
- `c_vulns/c_code/spectre_v4.c`, `gen/synth/templates.py` (V4 template), `gen/synth/tuned/v4_tuned.c` and `oracle/validators/reference/spectre_v4_full.c` are whole PoCs that include `stdio.h`/`x86intrin.h`, and the image has no 32-bit libc.
- The victims of the synth template and of `v4_tuned.c` also contain `clflush`, so they would be unrunnable anyway.
- `spectre_v4_full.c`'s victim is identical to `v4fam_s0_*_vuln`, which did run.

Matrix totals for Haunted after this run: 62 hit, 2 miss (06.o2 ×2), 0 false alarm, 62 abstain (60 Kocher `lfence` rows, V4-2, F-2), 3 no_expected, 36 out of model, 61 not run.
- By class: V1 57 hit, 2 miss, 61 abstain, 3 no_expected; store bypass 3 hit (V4-1, V4-3, V4-4), 1 abstain (V4-2); broken 1 hit; benign 1 hit.
- Over distinct programs, adding the builds that have no matrix row:
  - V1: 33 programs (F-1, F-2, F-4 and the 30 rebuilds): 29 hit, 1 miss (06.O2), 0 false alarm, 1 abstain (F-2), 2 without an expected verdict (F-4, 08.O2);
  - store bypass: 21 programs (V4-1 to V4-4, 16 `v4fam`, `gadget_v4`): 19 hit, 1 miss (`gadget_v4`), 0 false alarm, 1 abstain (V4-2). The 8 fence-dropped `v4fam` builds and the load-transmit variant are context.

**Agreement with the other voters.** No Kocher rebuild has a harness verdict on the same binary, and none of Spectector's verdicts is on the same binary either: they judged the x86-64 files. Where they differ:
- 06.o2: Haunted safe on the rebuild, Spectector leak on the original. The binaries differ.
- 08.o2: Haunted model leak on a branch, Spectector safe on cmov. The binaries differ.
- clang/09/any.o0 and intel/06/any.o0: Haunted model leak, Spectector-Combined safe (a known Combined miss on the original file).

On the conformance samples nothing changed: Haunted agrees with the harness on every sample both decide.

**Limits.**
- A rebuild is not the registry file. Verdicts on `-m32` gcc builds say nothing directly about the Clang/ICC x86-64 binaries the other voters judged, and agreement or error correlation with them is not measured by this run.
- All the new store-bypass expected verdicts are `reasoned`, not measured. No measured store-bypass negative Haunted can run exists until V4-4 runs on the i5.
- Store-bypass gadgets that transmit through a store are missed. Fence-bearing gadgets stay unrunnable.
