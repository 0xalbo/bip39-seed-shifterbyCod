# Proposed remediation plan for Seed Shifter 2.5.0 PC

**Release decision remains blocked for real funds.** The original ZIP has SHA-256 `3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458`. A01–A08, B02 and follow-up C01 apply to that release. B01 and B03 concern only the local R2.2 interface experiment. No fixes have been applied to the original. Use public, disposable fixtures throughout.

## Priority 0 · Establish the release baseline

Start A01 and A02 in parallel. Preserve the original archive and record any proposed product changes against a separate source revision.

| ID | Proposed action | Acceptance criteria |
|---|---|---|
| A01 | Obtain a publisher-signed release record and verify the publisher independently. Show the unsigned status at launch until authenticated. | An independent reviewer verifies that the signed record names the exact ZIP digest and rejects an altered copy. If publisher evidence is unavailable, keep the gate open. |
| A02 | Obtain the master requirements, exact source revision, locked dependencies, patches, tests, build instructions and standalone HTML. | Two clean builds reproduce every delivered page byte for byte. Compare the standalone file with Expert. Record the toolchain, results and all discrepancies. Any unexplained difference blocks release. |

## Priority 1 · Prevent misleading recovery and device decisions

Define the comparison states in A03 before implementing B02. Address A06 before making any device support claim. Validate changes on the source build from A02.

| ID | Proposed action | Acceptance criteria |
|---|---|---|
| A03 | Align creation, restore, QR, split and paper guidance around two full addresses at recorded paths. | Expert and Workbench default to two rows. Tests distinguish no reference, one match, two matches, rehearsal and mismatch. Show which paths remain unchecked and explain how to check nonconsecutive paths. |
| B02 | On mismatch, keep diagnostic comparisons visible and withhold export and secret disclosure actions. | A wrong first or second reference prevents CSV export and word reveal in both editions. Edits clear stale results. A fresh correct comparison restores the intended actions. |
| A06 | Disclose simulated hardware coverage before choosing Expert and at device selection. | Both entry points state the limitation. Each compatibility claim requires independent evidence for the named model and firmware under A08. |

## Priority 2 · Clarify records, passphrases and session controls

After A03, align related forms and printed material. A05 and A07 can proceed independently.

| ID | Proposed action | Acceptance criteria |
|---|---|---|
| A04 | Require an explicit original set size during recovery. Reserve paper fields for set label, threshold, size and member labels. | A blank size stops recovery. Verify both members of a 2-of-2 set and every pair of a 2-of-3 set with 12- and 24-word test fixtures. The sheet excludes secret material. |
| A05 | Explain Unicode NFKD equivalence in both Wallet Lab messages without changing derivation. | Both editions show consistent wording before and after input. Equivalent spellings yield identical test addresses and the trailing-space example yields a different result. |
| A07 | Explain temporary hiding, password-free Resume, Wallet Lab exit and Clear session separately. | In every edition, ordinary Resume restores a harmless marker and Clear removes it from view. Test manual hiding, Escape, tab changes and idle timeout separately. Document observed behavior without promising memory erasure. |

## Priority 3 · Preserve keyboard orientation

**C01** is an improvement request from the follow-up. Establish a focus target after returning from Restore. In both editions, test browser Back with keyboard navigation at narrow and desktop widths. Confirm that the trigger or a meaningful heading gets visible focus, the next Tab is logical and no old input is restored. Include a screen-reader walkthrough before any accessibility claim.

## Conditional work · R2.2 review copy only

Apply these requirements only if a future product adopts the experiment.

| ID | Dependency and action | Acceptance criteria |
|---|---|---|
| B01 | Decide the rehearsal policy before reusing review guidance. | A preview-only edition ends at preview. The guide and all entry points agree. No signing, account unlock or device request is available. |
| B03 | After A03 and A04, explain the one-row choice and user-assigned set labels. | First-time testers can record a second path and distinguish private labels from validated identifiers without assistance. |

## Final gate · Validate the exact candidate

**A08** follows the applicable changes above. Run the extracted ZIP on clean, offline Windows systems using each supported browser. Record OS, browser, device and firmware versions. Verify local-file startup, permission grant and denial, camera shutdown, physical print layout, interrupted sessions and recovery against independent reference software. Require documented results for every supported configuration. Leave untested capabilities unqualified.

Repeat all relevant checks on the final artifact, record its digest and obtain independent technical and human review before reconsidering release.

## PR #2 checkpoint

[Independent results](RETEST.md) support the tested recovery changes in the developer fixture. Preserve the regression cases on a source port. The signed distribution, clean builds, native platform evidence and final artifact retest remain outstanding. The developer has excluded the earlier R2.2 experiment.

**C02 · Priority 2.** Restore must show matching visible and accessible labels for words, hex and binary in both full editions. Clear old values on switching and keep QR in word mode. Check that equivalent inputs still give the same two public addresses. The review fixture passed this test. The original PC release retains the incorrect labels.

## Experimental PC Build 1

**C03 · Priority 1.** Align first-run restrictions, guide and launcher. A tester following every linked step should encounter no instruction to sign or connect a device. Verify the intended scope in both full editions.

**C04 · Priority 3.** Distinguish the next experimental build from the original on every entry screen and in the package name. Preserve the previous digest and document the new one. See [the package decision](EXPERIMENTAL_1.md).
