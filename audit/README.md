# Seed Shifter 2.5.0 PC · Audit index

**NOT READY for real funds.** Public examples only. The [PC import](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd) matches all 82 uploaded entries. Publisher authentication, the original source build and real-device validation remain outstanding. Only audit material belongs on this branch.

| Read | Purpose |
|---|---|
| [Experimental PC Build 1](EXPERIMENTAL_1.md) | Independent ZIP verification, tests, open package findings and limitations |
| [PR #2 retest](RETEST.md) | Independent comparison, recovery, guidance and keyboard results for the in-memory fixture |
| [Final report](FINAL_REPORT.md) | Decision, three rounds, follow-up, threat model, mathematics and results |
| [Findings](FINDINGS.md) | 15 records. Eleven concern the original PC release, two concern the excluded UI experiment and two concern Experimental Build 1. |
| [Remediation plan](REMEDIATION_PLAN.md) | Proposed priorities and acceptance criteria for the developer |
| [Coverage](COVERAGE.md) | What was checked, what is still untested and assumptions behind each result |
| [Decisions](DECISIONS.md) | Alternatives, disagreements and criteria for reassessment |
| [Developer handoff](HANDOFF.md) · [Status](STATUS.md) | Baseline, exact next actions, ownership and verification workflow |
| [Test guide](tests/README.md) · [Evidence](evidence/) | Safe repeatable checks and sanitized observations |
| [Evidence manifest](evidence/SHA256SUMS) | From the repository root run `sha256sum -c audit/evidence/SHA256SUMS` to check the recorded evidence. |

The reviewed commit is `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. Nine suites reproduced the documented observations, including known issues. The 77 public comparisons, 16 descriptor imports, eight QR imports and 16 share-pair imports agreed with expected results. This cannot certify unpredictability, signing or compatibility across devices.

**Coordination.** Continue in [draft PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1). The developer acknowledged the baseline and supplied the reviewed fixture. Authoritative source, publisher, build and platform evidence remain outstanding. Preserve the original files and keep corrections on a separate branch.
