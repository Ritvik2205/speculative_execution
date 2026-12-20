# Haunted on store-bypass samples

Type: task
Status: claimed
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Install Binsec/Haunted at a pinned commit and run it on the store-bypass samples: conformance V4-1, V4-2, V4-3 and any 32-bit ports of them, with a speculation-off run per sample. Record Secure / Insecure / Unknown per sample against the expected verdicts and the harness, add the column to the blind-spot matrix (`oracle/blindspot/`), and say whether Haunted can be true store bypass's second voter. Building and running it is third-party code: it needs the owner's go-ahead before anything executes.

Input (2026-12-06, from "Blind-spot matrix"): store bypass is the class with the thinnest cross-check. The harness decides it (with SSBD `prctl` only); Spectector-Combined `-v 4` finds V4-1, is right on V4-2 and misses V4-3 (whole-word memory model); no other verifier models it. Haunted is 32-bit x86 only ("Additional speculative verifiers"), so the 64-bit suite samples need ports, and a port must keep the store/load widths that V4-3 tests.

Owner go-ahead (2026-12-18): build and run Binsec/Haunted (third-party code) for this ticket.

## Results 2026-12-18 (agent run; read_by: agent (Claude), 2026-12-18; not yet reviewed by a person)

Commits `5578e1b41` (oracle/haunted: runner, verdict map, results, pin, tests), `92716295d` (Haunted column in the blind-spot matrix), `d26a1bb12` (32-bit ports). Pin: binsec/haunted `2508b22` on the authors' Zenodo image (md5 `0b7e09b6…`), run under QEMU user-mode (binsec hangs under Rosetta). Every spec-on run is paired with a spec-off run.

| sample | expected | Haunted |
|---|---|---|
| V4-1 | leak | model leak (store bypass only; Secure with speculation off) |
| V4-2 | safe | unrunnable: decoder has no `lfence` |
| V4-3 | leak | model leak (Spectector-Combined misses it) |
| V4-2 with `mfence` (context, not scored) | – | safe |
| F-1 / F-2 / F-4 / W-1 / BR-1 | leak / safe / undetermined / safe / broken | model leak / unrunnable (`lfence`) / safe / safe / broken |

Matrix: 5 hit, 0 miss, 0 false alarm, 2 abstain, 36 out of model, 181 not run.

Limits (checked in the pinned source by the agent): 32-bit x86 only, so no Revizor program (incl. the 6 "V4") can be judged; only `mfence` decodes (`lfence`, `sfence`, `clflush` crash it); Insecure counts as model leak, never leak; V4-3 port halves all widths (no 8-byte GPR load on IA-32); error correlation with the harness unmeasured (2 shared samples, no errors).

Provisional answer: qualifies as a second store-bypass model-leak voter on fence-free 32-bit programs, but **no runnable store-bypass negative has a harness verdict**, so its false-alarm rate is untested. Not resolved: owner decisions below.

Owner decisions open:
1. Accept a vote with no measured runnable negative, or first get harness verdicts on runnable negatives (the `mfence` twin; a fence-free sample whose store address resolves early)?
2. Patch Haunted's decoder so `lfence` behaves like `mfence` (changes third-party semantics)?
3. Recompile Kocher and the store-bypass C templates with `-m32` to widen coverage?

Owner 2026-12-18: (1) recompile Kocher and store-bypass C templates with `-m32` and run Haunted locally: yes; (2) queue a harness run of the V4-2 `mfence` twin on the i5 after the class top-up: yes (prepare locally now, run after ~22 Dec). Decoder patch for `lfence`: not chosen.

## -m32 coverage and V4-4 (2026-12-18; read_by: agent (Claude), 2026-12-18; not yet reviewed by a person)

Commits `461600447` (conformance V4-4 = V4-2 with `mfence`, expected safe written before any harness run; not in the frozen controls registry; i5 staging `oracle/haunted/stage_v4_mfence_i5.py`), `5065f103b` (`run_m32.py`, layouts/shims/entry stub, `results/m32*.jsonl`, matrix). No Haunted code changed; entry stub works around its crash on early `ret`/no `main`.

Per program: V1 33 → 29 hit, 1 miss (Kocher 06 at -O2: gcc masks the index, so Haunted is right about the binary), 1 abstain, 2 no expected. Store bypass 21 → 19 hit (v4fam vuln 8/8 leak, safe 8/8 safe), 1 miss (`gadget_v4`: store transmitter; Secure with spec on, spec-off run crashes), 1 abstain (V4-2, `lfence`). **0 false alarms on store bypass** (8 reasoned negatives, none hardware-measured yet). Kocher lfence variants not runnable (no `lfence` decode).

Open: (1) exclude compiler-masked rebuilds (06.o2) from "expected carries over"; (2) a Secure whose spec-off twin crashed: safe or abstain; (3) run V4-4 + V4-1 + V4-2 on the i5 after the top-up (`PHASES=contract SEEDS=10`, SMT off) — owner already approved.

Owner 2026-12-18: apply both rule changes in the round 2 store-bypass amendment; round-1/-m32 results stay as reported with the two cases flagged.

### Draft amendment (to append to prereg §8 after round 6's amendment is committed, before any round 2 store-bypass verdict)

**2026-12-18 (n-th): store bypass round 2, Binsec/Haunted as second voter**

Item amended: §2 round 2 (late voters) for store bypass. Written after Haunted's exploratory runs on the conformance ports and the -m32 rebuilds (commits 5578e1b41, 5065f103b, 461600447), which are context, not round 2 data, and before any round 2 verdict.

1. **Voter.** Binsec/Haunted pinned at `2508b22` (image digests in `oracle/verifier_versions.json` → `haunted`), mode `stl`, on IA-32 builds only. Every judged sample has a paired speculation-off run. Mapping: Insecure with spec on and Secure with spec off → model leak (never leak); Secure with spec on and Secure with spec off → safe; Insecure in both → broken; anything else, or a decoder rejection (`lfence`, `sfence`, `clflush`) → abstain.
2. **Crashed twin (new).** A Secure (or Insecure) spec-on run whose paired spec-off run crashes or times out is **abstain**, not safe or model leak.
3. **Expected verdicts across rebuilds (new).** A sample's expected verdict carries to a rebuild only if the rebuild keeps the leaking shape. A rebuild in which the compiler masks or clamps the secret-dependent index, or turns the branch into a `cmov`, gets **no expected verdict** (context only). This is decided from the disassembly by a static check written and committed before the round runs, never from Haunted's verdict.
4. **Gate.** Haunted votes on store bypass only if (a) it calls own/V4-1 model leak, and (b) the harness contract front end has an i5 verdict for conformance/V4-4 (V4-2 with `mfence`, expected safe) and Haunted calls V4-4 safe. If the harness calls V4-4 leak, Haunted's safe there is a disagreement and Haunted does not vote this round.
5. **Scope and tiers.** Store-bypass samples with an IA-32 build that decodes. Agreement with the harness is reported where both decide. Tiers follow the existing primary rule unchanged: Haunted counts as one model-leak voter (tier B needs a second independent model-leak voter; harness leak stays tier A on its own); Haunted alone gives tier C at most.

### 2026-12-20: i5 harness run of V4-1, V4-2 and V4-4

Run: default boot (SSBD via prctl), SMT off for the run and restored afterwards, `PHASES=contract SEEDS=10`, 3 processes per seed. Output: `oracle/haunted/results/v4_mfence_i5_{report.md,env.txt,runs.jsonl}`.

| job | expected | harness | Haunted |
|---|---|---|---|
| V4-1 (positive control, also the same-boot control at start and end) | leak | **leak** 10/10 (test 1 not broken 10/10) | model leak |
| V4-2 (lfence twin) | safe | **safe** 10/10 no recovery | unrunnable (cannot decode lfence) |
| V4-4 (V4-2 with mfence) | safe (reasoned, written before the run) | **safe** | **safe** |

There were 0 confident wrong readings out of 150.

The report's overall line says "Gate: FAIL" only because F-1, the V1 same-boot control, was not in this stage (`jobs.json` holds V4-1, V4-2 and V4-4 only), so it has zero runs and is shown as "abstain". Store-bypass verdicts need only the V4-1 same-boot control, which passed at the start and at the end.

**Gate item 4 is met.**
- (a) Haunted calls V4-1 a model leak.
- (b) The harness calls V4-4 safe, and Haunted also calls V4-4 safe.

Haunted therefore votes on store bypass this round. Open items (1) and (2) from the 2026-12-18 notes still stand.
