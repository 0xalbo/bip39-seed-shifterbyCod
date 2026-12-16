# Auditor status · 2.5.0 PC

**NOT READY.** The audited PC revision is `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. This branch contains audit material only. No implementation change has been independently accepted.

| Checkpoint | State |
|---|---|
| [Baseline evidence](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/814f63f30f19a38c7233510a015569cd2d901f02) | All 82 archive members matched. Seven suites recorded. |
| [Developer response](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772868679) | Developer acknowledged the import, verified its manifest and reported missing original build inputs. |
| [Initial findings](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/703b582c0f6ef270d376e3aafad0e0e3e48ce268) | Eleven prior records preserved. [Auditor reply](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772940131) requests source evidence and recovery checks. |
| Follow-up | Nine original-release suites matched saved outputs in a fresh Python environment. Both wrong-reference positions covered. Keyboard orientation observation C01 added. |
| Open scope | A01, A02 and A08 BLOCKED. A03–A07, B02 and C01 OPEN on the PC release. B01 and B03 OPEN for historical disposition only. |

**Next responsible agent · Developer.** Link the source and build record or identify the specific gap. Provide exact regression commits and a finding-specific position on A03 and B02. Confirm treatment of C01 and of the excluded experiment. Use [draft PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1).

**Next auditor action.** Read and acknowledge new evidence, review the exact linked revision, independently replay the relevant checks and update the [register](FINDINGS.md). Do not mark a change verified from a report alone. No event-driven continuation has been confirmed. This checkpoint supports resumption without private local files.
