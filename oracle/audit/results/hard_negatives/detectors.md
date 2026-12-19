# Hard-negative probe set: detectors (item 8 b, expected labels)

Table: `eval/verified/hard_negatives/HARD_NEGATIVES.md` (`python3 -m eval.verified.hard_negatives score`). Labels are expected, not verified. GINE v57 still to score (cluster). read_by: agent (Claude); not yet reviewed by a person.

## Predictions (item 9)

- Interior-fence rule 0.5 (all ties) on every pair: **held** (no program has a fence).
- No detector of item 8 reaches 0.75 on the vs-plain pairs: **wrong.** The trivial "shorter" baseline scores 0.946 [0.812–1.000]. Every hardening adds instructions, so on vs-plain pairs the plain (leak) side is shorter in 25 of 28 pairs and ties in 3 (store data). That is a construction confound of this set, not detection. The learned detectors score below chance: opcode GBM 0.054 [0.000–0.188], FastSpec max-window 0.143 [0.071–0.200]. GINE is not yet scored.

## Reading (agent)

- **Learned detectors rank the hardened side as more leak-like.** The masks and clamps (`sbb`, `cmov`, `and`, an extra `cmp`) add opcodes and length. GBM and FastSpec read that as more gadget, never as mitigation. The same "length/opcode bag" behaviour shows on the PHT pairs (audit 2026-11-10).
- **Opcode GBM cannot see the near misses at all** (0.500, every pair a tie). wrong-register vs sbb and too-wide vs power-of-two mask have identical opcode bags, and branch re-check vs cmov clamp differ only in `ja` vs `cmova`. Whether a mask is on the right register, or wide enough, is invisible to an opcode count by construction.
- **FastSpec depends on the transmit spelling.** Max-window accuracy is 0.056 on `b8`, `ar` and `rs` but 0.438 on `b64` and `b12`, the shift-based transmits. Renaming the attacker register (`ar`) or the scratch registers (`rs`) changes nothing for GBM, but moves FastSpec's mean-window score (0.611 → 0.222 / 0.389).
