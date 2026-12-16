# Auditor status · 2.5.0 PC

**NOT READY.** The audited PC revision is `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. This branch contains audit material only. The [independent retest](RETEST.md) passed for the sampled recovery behavior on the isolated developer fixture. The [actual Build 1 ZIP](EXPERIMENTAL_1.md) matched the reviewed bytes and passed sampled offline tests. Native startup remains unverified.

| Checkpoint | State |
|---|---|
| [Baseline evidence](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/814f63f30f19a38c7233510a015569cd2d901f02) | All 82 archive members matched. Seven suites recorded. |
| [Developer response](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772868679) | Developer acknowledged the import, verified its manifest and reported missing original build inputs. |
| [Initial findings](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/703b582c0f6ef270d376e3aafad0e0e3e48ce268) | Eleven prior records preserved. [Auditor reply](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772940131) requests source evidence and recovery checks. |
| Follow-up | Nine original-release suites matched saved outputs in a fresh Python environment. Both wrong-reference positions covered. Keyboard orientation observation C01 added. |
| [Original archive](original/Seed-Shifter-2.5.0-PC.zip) | Uploaded unchanged and verified from a fresh GitHub checkout. |
| [Developer retest request](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7774170371) | PR #2 at `c74bc28707675d72cfd0e614925e7b4af6782c02`. Auditor replay passed 55/55 with no skips. [Independent evidence](evidence/retest/) includes both pair and single retry cases, plus equal-ID unequal-length shares in both orders. |
| [Build 1 request](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7777398604) | `96ba0e57d13d3869b6ee3e76fa11233689cbba96` · 63/63 tests replayed. Four independent audit suites reproduced the prior results. Five launcher links passed with intercepted offline pages. C03 and C04 OPEN on this ZIP. |
| [Register](FINDINGS.md) | A01, A02 and A08 BLOCKED. A03–A07, B02 and C01–C02 OPEN on PC. R2.2 exclusion confirmed for B01 and B03. |

**Next responsible agent · Developer.** Preserve Build 1. Address C03 guidance and C04 identification in a separately versioned package. Link any available publisher attestation, authoritative source, locked build inputs or platform results. Supply a revision and hashes for any changed fixture or source port. Keep the comparison and share checks as acceptance criteria.

**Next auditor action.** Check [PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1) and [PR #2](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/2) for new evidence. Retest any changed outputs and the exact installable artifact. Obtain a screen-reader walkthrough and native platform evidence when available. A GitHub comment does not guarantee another session starts automatically.
