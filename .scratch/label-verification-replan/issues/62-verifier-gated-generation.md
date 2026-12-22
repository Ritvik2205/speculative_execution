# Verifier-gated generation

Type: task
Status: claimed
Blocked by: 60
Label: wayfinder:task
Map: ../map.md

## Question

Once the template produces sure gadgets from real cores, use the existing `gen/` generators (no new model work) as a supply of candidate bodies: every candidate is lifted, gated by template leak at 10/10, fenced twin, null-body controls and the broken check, and counted by canonical core against the targets. Report the yield of distinct canonical cores per i5 hour, compared with the minimiser's. Ticket 58 item 13.

## Notes

### 2026-12-20: Mac pilot (emulator only), `gen/gated_generation.py` (`gated-gen@1`)

The hardware half waits on ticket 60's i5 test, so this pilot runs only the Mac half of the gate.

Gate, in order:
1. body rules (prereg item 4);
2. render into `pht_v1` and compile;
3. pointer lift, dropping broken training inputs;
4. attacker-off render must not be wrappable;
5. dedupe by canonical core.

Benign and random controls get the same attacker-register search as the generated bodies (up to 6 candidates; any one counts). Settings: seed 20261220, n = 60 per source. Results: `gen/gated_runs/pilot_GATED.md` and `gen/gated_runs/pilot_gated.jsonl`.

| source | pass rules | wrappable (distinct cores) |
|---|---|---|
| generator_indexed_v3 | 1/60 | 0 |
| generator_expanded | 7/60 | 0 |
| random tokens | 6/60 | 0 |
| benign raw windows | 23/60 | 1 |
| benign, with jcc, slot stream | 29/60 | 2 |
| benign through the plain realiser | 28/60 | **8** |

Controls: empty and NOP bodies abstain; the reference body is wrappable.

Findings:
- The existing generators, used as they are, give nothing. Nearly every sample breaks the body rules. They were trained on whole functions, so they emit `call fn_target`, push/pop, prologues and `lfence`.
- The plain realiser applied to benign windows is the best supply so far: 13% wrappable, all 8 distinct. This matches the earlier finding that leaks come from the realiser's dataflow, not from the learned model (memory "Step 2: generator = benign"). For the sure-gadget set that does not matter: the source of a body does not affect whether it is verified.

Options, waiting on the owner:
- (a) constrained decoding: mask tokens that break the rules during sampling. This is not new model work;
- (b) treat realised benign windows as a source in their own right;
- (c) mechanical stripping of prologue lines (never fences).

### Hardware batch 1 (i5, 2026-12-21)

105 wrappable bodies from gated-gen@2 (90 realised benign, 15 masked generators) in `pht_v1`, 10 seeds. Results: `oracle/harness/pointer/results/template_gen1_261221/README.md`.
- **62 template leaks (tier A) out of 66 load-transmit bodies**, all with the full secret recovered in 10/10 seeds, twin and both null bodies clean. 62 leak/safe pairs (twins are verified safes).
- 37 store-transmit bodies get no verdict: the store positive control fails on this machine.
- 7 crashes and 2 broken: abstain.
- Implication: about 94% of wrappable load-transmit bodies are tier-A leaks. The 20,000-window gated-gen@3 run (in progress) should give roughly 1,000+ more.

### Hardware batch 2 (i5, 2026-12-21/22)

673 distinct load-transmit bodies from gated-gen@3. **611 template leaks** (91%), 16 body safe, 45 crash, 1 broken. Results: `oracle/harness/pointer/results/template_gen2_261221/README.md`. Running total of tier-A leaks from generation: 673 (62 + 611), each with a verified-safe fenced twin. The crash rate (~7%) is now worth investigating: body and twin crash together, so it is the build of that body, not the leak.
