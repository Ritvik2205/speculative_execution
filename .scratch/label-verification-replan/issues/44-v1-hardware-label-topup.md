# Top up the V1 hardware labels to ten replays

Type: task
Status: closed
Blocked by:
Label: wayfinder:task
Map: ../map.md

## Question

Bring the V1 Revizor labels used in the audit (`pairs_hw`, `pairs_hw_pool2`: 791 V1 pairs, up to about 1,580 programs) from 3 to 10 replays, as prereg amendment 2026-12-08 (third) requires before they vote.

Owner decision (2026-12-08): first a pre-registered random sample, stratified by pair set and kind, about 200 pairs (about 400 programs, about 2 days on the i5), then the rest in the background. The sample's seed and size go into a dated amendment before the run.

Note: Revizor is the only round 1 voter on these programs (harness adapter withdrawn; Spectector translates 7 of 1,072), so they reach tier C at most. The top-up makes those tier C labels flake-corrected; it does not verify them.

Reuse `oracle/revizor/scripts/flake_rerun.py` (same replay, config rewrite and recorded inputs) and the fixed launcher. Record the environment per pass.

## Progress (2026-12-08): ready for the owner to launch

- Sample drawn and pre-registered (prereg amendment 2026-12-08, fifth): 200 of 791 V1 pairs, seed 20261208, stratified by pair file and kind. The pairs share programs, so the population is 661 distinct programs, not about 1,580: phase a 317 programs (about 39 h), phase b 344 (about 42 h), 7 replays each at about 63 s.
- Every pair side maps to exactly one archived cell; all 661 have 3 recorded runs.
- Code: `oracle/revizor/scripts/v1_topup.py` (sample, report), `oracle/revizor/scripts/v1_topup_launch.sh`; the run is `flake_rerun.py run --arms smt_on --max-reps 7` per phase. Plans and meta in `oracle/revizor/results/v1_topup/`.
- Staged on the i5 in `~/rvzr_v1topup/`. The inputs had been cleaned off the i5, so 90 source directories (213 MB) were copied back from the checksum-verified archive into `~/rvzr_v1topup/src`; 3 baseline directories are still on the i5 at their original path. Preflight: phase a 317/317 ready, phase b 344/344 ready.

**Launch (owner):** `ssh -t i5 'sudo bash ~/rvzr_v1topup/launch.sh'`. Progress: `tail -f ~/rvzr_v1topup/a/run.log`, then `b/run.log`. Running it again resumes.

### Phase c: V1 positive controls (added 2026-12-08)

The three V1 positive-control programs (`revizor/SPECTRE_V1/violation-260918-{174716,174923,175049}/original`) are in neither phase, so their Revizor vote would stay uncovered in the rejection test. Their negative twins (`fence_all`) are in a and b. `python3 oracle/revizor/scripts/v1_topup.py controls` wrote `oracle/revizor/results/v1_topup/c/plan.jsonl` (3 programs, sources already staged on the i5 with a/b).

Run after phase b finishes, on the i5:

    mkdir -p ~/rvzr_v1topup/c && ln -sfn ../src ~/rvzr_v1topup/c/src   # plan.jsonl copied from the Mac
    PY=~/sca-fuzzer/venv/bin/python; R=~/rvzr_v1topup
    sudo $PY $R/flake_rerun.py run --root $R/c --preflight-only && \
      sudo systemd-inhibit --what=sleep:idle:handle-lid-switch --why='V1 controls top-up' \
        $PY $R/flake_rerun.py run --arms smt_on --max-reps 7 --root $R/c >> $R/c/run.log 2>&1

(About 20 minutes; same flags as `v1_topup_launch.sh`. The executor module must still be the one loaded for a/b.)

**Phase a done 2026-12-10 02:31** (i5, SMT on, AC on, no reboot; 2,219 runs, 0 errors, 7 boots in `env.jsonl`). 10-replay verdicts over 317 programs: 156 mitigated -> 0/10 (all 156), 161 vulnerable -> 141 at 10/10, 20 flaky (new 7 runs: 12 at 6/7, 3 at 5/7, 3 at 4/7, 1 at 3/7, 1 at 1/7). Report: `oracle/revizor/results/v1_topup/report.md`. Phase b started straight after (pass 2/7 at 07:21, about 75 runs an hour, so done around Fri 11 Dec mid-morning); phase c follows by hand.

**Phase b done 2026-12-11 ~10:30** (i5, SMT on, AC on, no reboot since 2026-12-08 17:02; kernel 7.0.0-44-generic, Revizor `df67198b` clean; 2,408 runs, 0 errors, 7 boots-records in `env.jsonl`, all the same boot). 10-replay verdicts over 344 programs: 184 mitigated -> mitigated, **1 mitigated -> flaky** (a 3-run "mitigated" label that violates on replay), 144 vulnerable -> vulnerable, 15 vulnerable -> flaky. Pairs: 303 vulnerable/mitigated, 36 flaky/mitigated. Report regenerated: `python3 oracle/revizor/scripts/v1_topup.py report --root oracle/revizor/results/v1_topup`.

Phase c staged on the i5 (`~/rvzr_v1topup/c/{plan.jsonl,src}`) with `~/rvzr_v1topup/launch_c.sh` (preflight, then the same run flags in tmux `v1topup_c`). Needs sudo: `ssh -t i5 'sudo bash ~/rvzr_v1topup/launch_c.sh'`.

## Answer (2026-12-11)

All 664 programs (phase a 317, b 344, c 3 controls) now have 10 replays on the i5 (SMT on, one boot, kernel 7.0.0-44-generic, Revizor `df67198b`; 4,648 runs, 0 errors). Verdicts: 285 vulnerable at 10/10 among pair programs, 333 mitigated, 36 flaky (5.4%), 7 unrunnable; the 3 V1 positive controls are 10/10 vulnerable. Of 341 mitigated 3-run labels, 1 turned flaky; of 320 vulnerable 3-run labels, 35 turned flaky and none reversed. Report `oracle/revizor/results/v1_topup/report.md`; joined into PHT round 1.
