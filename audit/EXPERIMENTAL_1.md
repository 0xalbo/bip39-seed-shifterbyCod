# Independent package verdict · Experimental PC Build 1

**Integrity and sampled recovery behavior passed. General release remains NOT READY.** Use disposable examples offline only. Do not enter a real backup, sign, connect a device, fund a wallet or broadcast anything. For a first check use the built-in Watch only example. The archive has conflicting instructions about signing and devices, recorded as [C03](FINDINGS.md#c03).

| Identity | Verified value |
|---|---|
| [GitHub ZIP](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/96ba0e57d13d3869b6ee3e76fa11233689cbba96/experimental/Seed-Shifter-2.5.0-PC-experimental.1.zip) | 3,516,771 bytes at `96ba0e57d13d3869b6ee3e76fa11233689cbba96` |
| ZIP SHA-256 | `95754053366b030360b87d50d77a088dd8adb9a84f1a9927e4374d18661027fc` |
| Previous review | Seven outputs matched [the earlier independent retest](RETEST.md) at `c74bc28707675d72cfd0e614925e7b4af6782c02`. |
| Original 2.5.0 PC | All 82 original inputs in the checkout remain unchanged relative to `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. |

## What passed

The auditor retrieved the exact GitHub object, compared it to the accompanying checksum and reproduced the ZIP byte for byte with the developer packager under Python 3.12.14. That establishes repeatability of this packaging step. It does not establish who published the original application or reproduce its missing development build. No separate Python 3.13 run by the auditor is claimed.

The independent reader checked the entire ZIP digest before parsing, extracted into an empty directory and verified 84 unique regular files with no CRC errors. The six HTML pages and text guide matched the earlier seven audited hashes. The other files were 75 unchanged notices, the experimental first-run note and the internal hash list covering 83 entries.

| Check | Actual result on extracted files |
|---|---|
| Launcher | All five relative links opened by keyboard and returned to the launcher. The public Watch only example gave the two expected receive rows and Clear removed them. |
| A03, B02 | 80 comparison states across four forms. Wrong references kept diagnostic rows without export or disclosure controls. A fresh trusted pair resolved a pair failure. Correcting a lone failure restored a clearly partial result. |
| A04 | 48 successful recoveries across two set sizes, two supported lengths, both full editions and the reference library. All 68 selected negative attempts were rejected, including four unequal-length pairs with matching identifiers and valid checksums. |
| A01 disclosure, A05–A07, C01–C02 | Unsigned and simulation warnings, equivalent passphrase examples, format labels, keyboard return and session checks reproduced the [earlier observations](RETEST.md#further-checks-and-disposition). No screen-reader or native visibility assurance. |
| Developer tests | 63/63 passed with zero skips. 40 were extracted-page browser tests, 12 characterized the original and 11 concerned integrity, inventory or builds. All 12 ordered input-mode switches passed across both full editions. |

The four auditor suites used freshly extracted bytes without importing the developer builder. Their sanitized outputs matched the earlier records byte for byte. [Run record](evidence/experimental-1/replay.json) · [Launcher and guidance evidence](evidence/experimental-1/launcher.json) · [Reproduce](tests/README.md#experimental-pc-build-1)

## Boundaries and next action

The direct local launcher attempt stopped at Chromium policy error `ERR_BLOCKED_BY_ADMINISTRATOR` before the application started. Offline Linux Chromium 156.0.8078.79 with Playwright 1.62.0 ran separate checks by intercepting document requests in isolated contexts. This proves neither success nor failure of opening the ZIP contents directly on Windows. No live inputs, external transactions, signing, connected hardware, real camera or physical printer were involved.

A01 publisher authentication, A02 authoritative source and build, and A08 Windows and device evidence remain blocked. The developer should reconcile the first-run guidance with the linked guide and visible actions, and give the next build an unmistakable identifier ([C04](FINDINGS.md#c04)). Preserve this archive unchanged. Submit any revision with new hashes and test evidence on [PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1). The auditor will verify changed outputs against their own reviewed records.
