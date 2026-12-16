# Developer checkpoint for Seed Shifter 2.5.0 PC

**Experimental, NOT READY for real funds.** These changes are for independent review with public test data. The developer branch preserves the PC distribution. Opening the root launcher still opens the original build.

| Record | Reference |
|---|---|
| Coordination | [Auditor PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1) and [developer PR #2](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/2) |
| Imported PC distribution | `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Audit checkpoint | [Register](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/b34a2169a76e8a12a3eefc8c06873f41b968d9d0/audit/FINDINGS.md) and [auditor handoff](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/b34a2169a76e8a12a3eefc8c06873f41b968d9d0/audit/HANDOFF.md) |
| Developer baseline checks | `ebe5c98ba664de87a656f6db175c41979b2c3c81` |
| First implementation | `568ae843d998ecb3bd6c5b94ce07029f07929322` |
| Interoperability tests | `0158b55eff62580ac5e4d0e4974c0110046a2481` |
| Retry guidance | `5255968ce7350d0ca288c3febcab67ed169f081a` |
| Share test refinements | `3c505233f78bb45c7c2e033da306b13960c322e8` |
| Independently tested developer revision | [`c74bc28707675d72cfd0e614925e7b4af6782c02`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02) |
| Original PC ZIP SHA-256 | `3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458` |
| [First review manifest](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/568ae843d998ecb3bd6c5b94ce07029f07929322/development/REVIEW_SHA256SUMS) SHA-256 | `e85243860ff3e21ad2cc79108ce60083726cc954f88207462d8b336a74aa924e` |

## Independent review of the in-memory build

The [auditor’s retest](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/b34a2169a76e8a12a3eefc8c06873f41b968d9d0/audit/RETEST.md) covers the developer revision above. The auditor replayed 45 tests on the first implementation and 55 on the updated implementation, with no skips. Separate checks on the updated build covered 80 comparison states and 48 share recoveries. The share suites use the same reference libraries. The counts overlap with developer coverage and should not be added together.

The developer follow-up changes only tests and this document. All 58 developer tests passed without skips in offline Linux Chromium. The seven review outputs are identical to those the auditor tested. The original PC findings remain open or blocked as recorded in the [register](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/b34a2169a76e8a12a3eefc8c06873f41b968d9d0/audit/FINDINGS.md). B01 and B03 concern only the excluded experiment.

## Updated recovery checks

The [current review manifest](REVIEW_SHA256SUMS) has SHA-256 `45d4b5ea513a756e01ed649c9ad575afe2f0c6e188342a29f19cc676f2f803a9`. Only the in-memory Workbench and Expert pages changed since the first review. Both now explain how to resolve a failed address pair. The guard and all cryptographic operations are unchanged.

### A03 and B02 · Recovery after a mismatch

The [path tests](../tests/test_reference_paths.py) cover network changes, different start indices and an explicit path. They exercise both editions in Restore and Explore.

| Trusted comparison that failed | Actions remain blocked after | Recovery in the same form |
|---|---|---|
| One address | Clearing the field or switching to rehearsal | A correct trusted address restores controls. The result is partial and the second row stays unchecked. |
| Two addresses | Clearing either record, switching to rehearsal or matching two addresses separately | A fresh trusted pair at consecutive paths restores controls. Both editions now explain why the addresses must be checked together. |

The [descriptor checks](../tests/test_descriptor_interop.py) compare the receive and change records after a correction under BIP44, BIP49, BIP84 and BIP86. All 16 descriptors matched `embit`, including key origins and checksums. Watch only displayed the expected 32 addresses. Each of 16 fingerprint edits cleared stale rows and caused a checksum rejection.

### A04 · Share recovery

The [interoperability tests](../tests/test_share_interop.py) cover 16-byte and 32-byte public patterns, the only pair of a two-member set and every pair of a three-member set. Both full editions take part.

| Direction | Expected result |
|---|---|
| App to `shamir-mnemonic` | 16 pairs recover the exact ascending byte pattern, including its leading zero. |
| Reference to app | 16 pairs entered in reverse member order recover the expected English words from `embit`. |
| Workbench to Expert and Expert to Workbench | 16 pairs recover a descending pattern ending in zero. |

Twenty negative checks cover blank, duplicate, truncated, checksum-damaged, mixed-set, different-length, nonextendable, incompatible-exponent and missing-profile cases across both editions. The unequal-length cases use matching identifiers, different member indices and valid checksums in both input orders. The transcription test requires the completion heading and removal of both share fields.

Both reference libraries are test dependencies only. The checks cover a single share profile. They cannot establish long-term recovery.

## Reproduce the checks

Review the code first. In an isolated Linux environment prepare the [test packages](../tests/requirements.txt) and a trusted Chromium binary. If using the first checkpoint’s test environment, also install `shamir-mnemonic==0.3.0` and `embit==0.8.0` before disconnecting. The recorded setup used Python 3.12.14, Playwright 1.62.0 and Debian Chromium 156.0.8078.79. Set `TEST_CHROMIUM` if the executable is outside PATH. Work offline without existing browser profiles, devices or private data. Run from the repository root.

```sh
python3 tests/verify_baseline.py
python3 -m development.fixture | cmp - development/REVIEW_SHA256SUMS
sha256sum development/REVIEW_SHA256SUMS
python3 -m unittest discover -s tests -v
```

The standard-library [builder](fixture.py) checks the fixed manifest and 82 original inputs first. It applies targeted changes in memory to six HTML pages and the text guide, then recomputes affected inline policy hashes. No server, generated page on disk, distribution archive or signature is produced. The seven paths in the review manifest name in-memory outputs. Compare the builder's stdout to that manifest. The root `SHA256SUMS` covers the unchanged distribution.

An independent reviewer can inspect `development.fixture.fixture()`, which returns a mapping from relative names to bytes. Review each changed page against the original and the exact digest before loading it. The developer tests use a fresh offline browser context, block service workers and fulfill only known documents at a synthetic origin. A successful characterization test on the original can reproduce a problem. Separate candidate assertions check the proposed behavior. Logs and evidence should contain no input data, generated shares or browser traces.

## Decisions and evidence

**A03 and B02.** The original renderer reduced the supplied comparisons to a single yes or no. It then built QR and export controls on both outcomes. Restore appended a word reveal independently. The [reference logic](references.js) now labels each displayed path, states how many rows were checked, and separates rehearsal, unverified, partial, matched, mismatch and pending states. A lookup without reference inputs stays a lookup. Creation starts with two rows. Nonconsecutive paths require separate comparisons. Hexadecimal and binary inputs get format-specific labels.

We chose to retain diagnostic addresses and paths after a mismatch. Hiding the whole result would make a transcription error harder to locate. A warning beside active controls would still allow immediate reuse. Instead, the renderer omits the controls before it creates them. In the same form, every reference must match on a fresh comparison. Supply at least as many references as in the failed comparison and retain any requirement for trusted records. For example, a failed trusted pair cannot be cleared by deleting the second reference or switching to rehearsal. The guard keeps a count and a Boolean. It does not retain a wallet identifier, authenticate records, prove ownership or persist across view changes. A new view starts a new check. Public diagnostics can still be read manually.

| Scope | Change and observable evidence | Boundary |
|---|---|---|
| A03, B02 | [Restore](../tests/test_recovery.py) and [Explore](../tests/test_explore.py) exercise wrong first and wrong second, stale result removal and fresh corrections in both full editions. [SeedQR](../tests/test_seedqr.py) checks eight public Standard and Compact imports. | Only public descriptors were read from the page. No file export, secret key reveal, signing, transaction or optical camera test. |
| A04 | [Share tests](../tests/test_shares.py) cover deliberate size choice, 16 internal pair round trips, missing sizes and eight incompatible member-three cases. The record labels fit on simulated A4 and Letter sheets. | Two supplied shares cannot establish the original set size. Operator labels do not authenticate a set. The new reference checks cover one profile. Physical print testing remains open. |
| A05 | [Wallet vectors](../tests/test_wallet_vectors.py) check NFKD equivalence, significant spaces, BIP39 checksums and BIP84 paths. [Guidance tests](../tests/test_guidance.py) check initial and edited Wallet Lab text. | Wording changed. No derivation change or proof about every passphrase. |
| A06, A07 | Simulation limits are visible at entry. Tests cover masking, password-free resume, clearing, manual lab exit, simulated tab visibility and a virtual clock near idle limits. | No native device, OS suspension, software account or memory erasure assurance. |
| C01 | [Keyboard tests](../tests/test_focus.py) compare Back from Restore, Tab and Forward at 320 and 1280 CSS pixels. Focus returns to the initiating button after the existing reset, without keeping a reference to the old form. | Chromium accessibility tree only. Human assistive technology review remains open. |
| C02 | [Format checks](../tests/test_candidate.py) reproduce word-spacing advice in the original hexadecimal and binary fields. Tests cover all six format switches per edition with populated results. Each switch updates the visible label and accessible name and clears old input and results. Only word mode offers QR. Equivalent inputs yield the same two public addresses. | The tests check Chromium’s accessible names. Spoken feedback and user comprehension remain open. |
| A01, A02 | Launcher and editions identify unsigned status. [Integrity checks](../tests/test_release_integrity.py) reject drift and [fixture checks](../tests/test_candidate.py) compare all nine inline hashes and the original policy directives. | No publisher authentication. This fixture cannot establish the original source or build. |
| B01, B03 | The separate R2.2 experiment is excluded. No preview-only claim. The new prompts distinguish consecutive addresses and operator-assigned labels. | No reuse of that experiment or human usability sign-off. |

## What remains

**Auditor** — the [reviewed build](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7774376985) stays pinned. Compare future output digests against that checkpoint and independently retest changed behavior and the exact installable artifact. Record results and outstanding uncertainty on #1.

**Developer** — read #1, #2, new issues and the latest audit branch before resuming. Check the commit and compare prior replies to avoid repeating work. Preserve the release and audit history. If the original development revision becomes available, port the changes into that source, review the original lockfile and patches, rebuild independently and compare the actual outputs. Recheck any changed artifacts. Link the commit, SHA-256, results, limits and next action to the original thread.

**Blocked** — A01 needs independent publisher binding. A02 needs the original development revision, dependencies, toolchain, patches, tests, standalone copy and requirements. The PC ZIP on the audit branch is the same distribution. Its 75 notice files include only selected dependency sources. A08 needs offline Windows local-file testing and physical device and peripheral evidence. The optional online relay is absent. No platform or release recommendation follows from these developer tests.
