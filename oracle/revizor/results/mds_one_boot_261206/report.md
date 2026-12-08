# MDS one-boot replay: results

## Filters on vs off (recorded inputs)

| group | program | filters on | filters off |
|---|---|---|---|
| aug_mds | violation-260811-074739 | 10/10 | 10/10 |
| aug_mds | violation-260811-074926 | 10/10 | 10/10 |
| aug_mds | violation-260811-075123 | 10/10 | 10/10 |
| oct_mds | violation-260918-134807 | 10/10 | 9/10 |
| oct_mds | violation-260918-140644 | 0/10 | 0/10 |
| oct_mds | violation-260918-142440 | 10/10 | 10/10 |
| oct_mds | violation-260918-133242 | 10/10 | 10/10 |
| oct_mds | violation-260918-150902 | 10/10 | 10/10 |
| l1tf_control | violation-260811-075907 | 10/10 | 10/10 |
| l1tf_control | violation-260811-080043 | 10/10 | 10/10 |

| group | arm | violation | none | error |
|---|---|---|---|---|
| filters:aug_mds | filters_off | 30 | 0 | 0 |
| filters:aug_mds | filters_on | 30 | 0 | 0 |
| filters:l1tf_control | filters_off | 20 | 0 | 0 |
| filters:l1tf_control | filters_on | 20 | 0 | 0 |
| filters:oct_mds | filters_off | 39 | 11 | 0 |
| filters:oct_mds | filters_on | 40 | 10 | 0 |
| nullinj:aug_mds | nullinj-assist | 1 | 8 | 0 |
| nullinj:aug_mds | seq-assist | 1 | 8 | 0 |
| nullinj:oct_mds | nullinj-assist | 5 | 10 | 0 |
| nullinj:oct_mds | seq-assist | 7 | 8 | 0 |

## nullinj-assist vs seq-assist (fresh inputs, paired seeds)

| group | program | nullinj-assist | seq-assist | eff. classes (nullinj / seq) |
|---|---|---|---|---|
| aug_mds | violation-260811-074739 | 1/3 | 1/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| aug_mds | violation-260811-074926 | 0/3 | 0/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| aug_mds | violation-260811-075123 | 0/3 | 0/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| oct_mds | violation-260918-134807 | 1/3 | 1/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| oct_mds | violation-260918-140644 | 0/3 | 1/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| oct_mds | violation-260918-142440 | 2/3 | 2/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| oct_mds | violation-260918-133242 | 0/3 | 0/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |
| oct_mds | violation-260918-150902 | 2/3 | 3/3 | [100.0, 100.0, 100.0] / [100.0, 100.0, 100.0] |

## Environment

13 block records.
- revizor_commit: df67198bf0b6711fb9689b2cc9e97ebfc6379696
- kernel: 7.0.0-44-generic
- boot: 2026-12-06 02:05:43
- cmdline: BOOT_IMAGE=/boot/vmlinuz-7.0.0-44-generic root=UUID=83712993-ebc7-4775-b318-6ec04fcd27f8 ro quiet splash crashkernel=2G-4G:320M,4G-32G:512M,32G-64G:1024M,64G-128G:2048M,128G-:4096M
- microcode: 0xfa
- smt: on
- ac_online: 1
- governor: powersave
- executor_ko_md5: 981bce4bb6d50684dd3ddacca2dff805
- mds: Mitigation: Clear CPU buffers; SMT vulnerable
- l1tf: Mitigation: PTE Inversion; VMX: conditional cache flushes, SMT vulnerable
