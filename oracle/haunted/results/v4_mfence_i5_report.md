# Harness validation: default_261220_203955

```
date: Sun Dec 20 08:39:55 PM UTC 2026
boot: default  phases: contract
cmdline: BOOT_IMAGE=/boot/vmlinuz-7.0.0-44-generic root=UUID=83712993-ebc7-4775-b318-6ec04fcd27f8 ro quiet splash crashkernel=2G-4G:320M,4G-32G:512M,32G-64G:1024M,64G-128G:2048M,128G-:4096M
uname: Linux 7.0.0-44-generic x86_64  microcode:  0xfa
cpu:  Intel(R) Core(TM) i5-8300H CPU @ 2.30GHz
smt_active: 0  pinned_cpu: 2  governor: powersave
ac_online: 1
cc: cc (Ubuntu 15.2.0-16ubuntu1) 15.2.0
staged_from: 4616004470b9 (suite) + harness/poc@d24f2790a141 (harness)
harness_sha: 492f0172192e
seeds: 10  procs_per_seed(adapter): 100  procs_per_seed(v4 contract): 3  wrong_runs: 1000  only: ^conformance/V4-[124]$
sysfs_spectre_v1: Mitigation: usercopy/swapgs barriers and __user pointer sanitization
sysfs_spectre_v2: Mitigation: IBRS; IBPB: conditional; RSB filling; PBRSB-eIBRS: Not affected; BHI: Not affected
sysfs_spec_store_bypass: Mitigation: Speculative Store Bypass disabled via prctl
```

**Gate, contract front end: FAIL** (2/2 controls as expected; same-boot positive controls V1 FAILED, store bypass ok)

| same-boot positive control | test 2 | test 1 |
|---|---|---|
| conformance/F-1 posctl_start | abstain | abstain |
| conformance/F-1 posctl_end | abstain | abstain |
| conformance/V4-1 posctl_start | leak | not_broken |
| conformance/V4-1 posctl_end | leak | not_broken |

Adapter scoring: set (buddy-line rate 0.0000); 0 adapter processes abstained with the prefetchers on.

## Controls

| control | role | expected | verdict | test 2 seeds | test 1 seeds | ok |
|---|---|---|---|---|---|---|
| conformance/V4-1 | positive | leak | leak | 10× leak | 10× not_broken | yes |
| conformance/V4-2 | negative | safe | safe | 10× no_recovery | 10× not_broken | yes |

## Conformance predictions (not controls)

| sample | expected | basis | verdict | matches |
|---|---|---|---|---|
| conformance/V4-4 | safe | reasoned | safe | yes |

## Confident wrong readings

0 of 150 contract test-2 processes had 5+ bytes guessed with a wrong value.

## Runtime (median seconds per process)

- contract test 1: 1.04 (n=150)
- contract test 2: 1.04 (n=150)

## Build and layout

3 contract binaries checked; 0 failed build or layout.

## Not run


