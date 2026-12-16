# Findings register · Seed Shifter 2.5.0 PC

**Eleven records concern the imported release.** A01–A08 and B02 came from the three rounds. C01 and C02 were added during repository follow-up. **Two historical records.** B01 and B03 apply only to the later local review experiment. **Two further findings concern Experimental PC Build 1.** [C03 and C04](EXPERIMENTAL_1.md) bring the register to fifteen permanent IDs. Secondary labels in parentheses preserve the original review notes. The original application remains unchanged.

Severity estimates user impact. Confidence describes evidence for the observed condition. INFORMATIONAL identifies an evidence gap. A release decision can be blocked by a gap even without a confirmed high-severity software flaw. No critical or high-severity software defect was confirmed. BLOCKED means a prerequisite for the claim is missing. OPEN requests a product or engineering response. Reproducing a concern does not verify its correction.

| ID | Severity | Status | Component | Decision needed |
|---|---|---|---|---|
| [A01](#a01) | INFORMATIONAL | BLOCKED | Release distribution and launcher | Authenticate the release before trusting it |
| [A02](#a02) | INFORMATIONAL | BLOCKED | Build chain, dependencies and standalone edition | Establish source and build provenance |
| [A03](#a03) | MEDIUM | OPEN | Expert and Workbench · creation, Restore, QR and paper guidance | Distinguish one reference from two |
| [A04](#a04) | LOW | OPEN | Threshold recovery drill and wallet settings sheet | Require an explicit share-set record |
| [A05](#a05) | LOW | OPEN | Wallet Lab wording in both full editions | Correct the passphrase uniqueness claim |
| [A06](#a06) | MEDIUM | OPEN | Expert launcher and hardware guidance | Disclose simulated device testing before selection |
| [A07](#a07) | LOW | OPEN | All edition headers, mask dialogs and guide | Explain resumable hiding and Wallet Lab exit |
| [A08](#a08) | INFORMATIONAL | BLOCKED | Windows local files, browser permissions and peripherals | Qualify the documented Windows and device workflow |
| [B01](#b01) | MEDIUM | VERIFIED exclusion | Historical R2.2 guide and Wallet Lab only | Align the rehearsal policy with the interface |
| [B02](#b02) | MEDIUM | OPEN | Expert and Workbench · Restore results and exports | Limit reuse of results after an identity mismatch |
| [B03](#b03) | LOW | VERIFIED exclusion | Historical R2.2 creation and record prompts only | Explain the second path and set-label origin |
| [C01](#c01) | IMPROVEMENT | OPEN | Keyboard navigation | Preserve orientation on browser Back |
| [C02](#c02) | LOW | OPEN | Restore input labels | Match raw input advice to the selected format |
| [C03](#c03) | MEDIUM | OPEN | Build 1 first-run instructions, guide and launcher | Reconcile advice on device use and signing |
| [C04](#c04) | IMPROVEMENT | OPEN | Build 1 launcher | Distinguish experimental packages on screen |

**Scope of status.** Rows A01 through C02 retain the original PC and historical experiment dispositions. The [package retest](EXPERIMENTAL_1.md) records which behavior was verified in Build 1. C03 and C04 apply to that package. For the separate in-memory fixture at `c74bc28707675d72cfd0e614925e7b4af6782c02`, each record below distinguishes the developer response from the [independent retest](RETEST.md). A fixture result does not close a release finding. For B01 and B03, VERIFIED means the decision to exclude R2.2 is documented and confirmed. Neither feature is approved for reuse.

## A01

**Authenticate the release before trusting it**

| Field | Record |
|---|---|
| Severity · confidence | INFORMATIONAL · High for the stated observation |
| Affected component | Release distribution and launcher |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | BLOCKED · Developer for evidence or proposed change. Auditor for independent retest. |
| Requirement or standard | Release integrity and the separately trusted record required by START-HERE. |
| Developer response | Added unsigned status before entry and to each edition. Publisher proof is still absent. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | Entry disclosure verified. Publisher identity remains BLOCKED. |

**Observation.** The PC ZIP and imported files have no independently authenticated signature. The text guide discloses this. The launcher gives a general experimental-use warning but omits the authentication limit.

**Evidence.** [START-HERE lines 8–10](../START-HERE.txt#L8-L10), [launcher lines 108–115](../index.html#L108-L115), [release comparison](evidence/release.json).

**Potential impact.** Matching an untrusted checksum could be mistaken for confirmation of who published the software.

**Recommended remediation.** Provide a publisher-signed manifest with an independently verified key or channel. State the authentication limit on entry.

**Acceptance criteria.** Identify the exact ZIP and verify the publisher binding independently. Show rejection of an altered test artifact and explain the limitation before users enter any data.

**Independent verification.** All 82 entries matched the uploaded bytes and the pinned Git objects. The separately trusted publisher identity is still missing.

**Remaining uncertainty.** Whether the publisher maintains a signed record elsewhere is unknown.

## A02

**Establish source and build provenance**

| Field | Record |
|---|---|
| Severity · confidence | INFORMATIONAL · High for the stated observation |
| Affected component | Build chain, dependencies and standalone edition |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | BLOCKED · Developer for evidence or proposed change. Auditor for independent retest. |
| Requirement or standard | Build reproducibility, source-to-artifact traceability and edition identity. |
| Developer response | Reports no authoritative source, build system, lockfile or patch history in the release checkout. No separate source revision supplied. [Developer checkpoint](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772868679) |
| Implementation reference | None submitted. No correction verified. |

**Observation.** The import contains bundled HTML, attribution and selected TypeScript. It lacks the authoritative development revision, full source, build tooling, locked inputs, original tests, master audit specification and separately distributed standalone HTML. The optional relay is excluded.

**Evidence.** [Repository scope](../README.md), [standalone claim](../START-HERE.txt#L42-L44), [source archive description](../START-HERE.txt#L91-L94), [component notes](evidence/SOURCES.md).

**Potential impact.** Reviewers cannot tie every dependency and modification to reviewed source or confirm that the standalone file equals Expert. Missing requirements also prevent complete traceability.

**Recommended remediation.** Supply the source commit, toolchain, locks, patches, test and release records, master and standalone artifact. Separate verification of the relay from this PC scope.

**Acceptance criteria.** Independently rebuild from pinned inputs twice. Compare all outputs and standalone Expert bytes to the named artifacts. Explain each difference and map the documented requirements to checks.

**Independent verification.** Inventory, inline policy digests and selected word lists checked. No original source rebuild was possible. Reconstructing an experimental overlay never closes this item.

**Remaining uncertainty.** An unrelated source revision, upstream version label or partial notice tree cannot establish exact equivalence.

## A03

**Distinguish one reference from two** (REC-1)

| Field | Record |
|---|---|
| Severity · confidence | MEDIUM · High for the stated observation |
| Affected component | Expert and Workbench · creation, Restore, QR and paper guidance |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | The recovery card requires two full addresses at known paths. BIP39 checksums cannot establish wallet identity. |
| Developer response | Defaulted to two rows and distinguished counts, unchecked paths, rehearsal and retry guidance. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | VERIFIED in the fixture. Four forms, either wrong slot, fresh pair and single-record corrections passed. Five-row behavior passed on replay. |

**Observation.** Restore shows two rows by default. A single matching trusted reference and two matching references produce the same full-match status. Creation defaults to one row. The card calls for two. The second field refers to the next path, which may differ from a separately recorded path.

**Evidence.** [Controls](evidence/interface.json), [QR prompts](evidence/qr_public.json), [recovery card](../release/recovery-card.html#L29-L31), [settings record](../release/wallet-record.html#L26-L29). In both full editions see lines 3397–3398 and 5448–5449, including “Full reference match”.

**Potential impact.** Someone could assume an unchecked second path or additional displayed rows were verified.

**Recommended remediation.** Report the number and exact paths compared, distinguish a partial check from a mismatch and align creation, QR, share and paper guidance.

**Acceptance criteria.** Exercise no reference, one match, two matches, a wrong first or second reference, rehearsal and five displayed rows. Clearly label unchecked paths and explain separate checks for nonconsecutive records.

**Independent verification.** Both original editions repeated the same message. No-reference and rehearsal states were distinct. Matching addresses themselves agreed with published examples.

**Remaining uncertainty.** The application cannot establish independence of a user-supplied reference. No loss or incorrect derived address was observed.

## A04

**Require an explicit share-set record** (REC-2)

| Field | Record |
|---|---|
| Severity · confidence | LOW · High for the stated observation |
| Affected component | Threshold recovery drill and wallet settings sheet |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | BIP39 Entropy EN v1 profile and [recorded-set instructions](../release/recovery-card.html#L24-L27). |
| Developer response | Required the original set size and added seven paper fields and assignment advice. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | VERIFIED for the sampled profile. All 48 independent pair checks passed. Both mixed-length orders were rejected with valid checksums and matching identifiers. |

**Observation.** The drill leaves the profile blank but preselects set size two. The paper sheet lacks dedicated set and member labels. The product warns that bare shares cannot establish the intended set size.

**Evidence.** [Controls](evidence/interface.json), [independent pair imports](evidence/shares.json), [wallet record](../release/wallet-record.html#L20-L32) and full editions line 5451, “Original set size”.

**Potential impact.** A user may misrecord a 2-of-3 plan, confuse separate sets or repeat a recovery with the wrong metadata.

**Recommended remediation.** Require a deliberate size choice. Provide private fields for nonsecret set and member labels, size, threshold and rehearsed pairs. Keep words off this form.

**Acceptance criteria.** Blank size stops the drill. Test the only pair of 2-of-2 and all pairs of 2-of-3 for both supported lengths. Confirm labels fit both paper sizes.

**Independent verification.** The default and missing fields were reproduced. The original converted all 16 correctly specified public pairs successfully.

**Remaining uncertainty.** Correct pair recovery cannot validate handwritten provenance, durable storage or field use by a real operator.

## A05

**Correct the passphrase uniqueness claim** (REC-3, ENT-01)

| Field | Record |
|---|---|
| Severity · confidence | LOW · High for the stated observation |
| Affected component | Wallet Lab wording in both full editions |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | [BIP39](https://bips.dev/39/) UTF-8 NFKD rules. |
| Developer response | Revised the initial and edited passphrase messages, preserving derivation. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | VERIFIED in the fixture. Six message routes and five public passphrase cases in each Restore edition passed. |

**Observation.** Wallet Lab says every passphrase selects a different wallet. Distinct Unicode inputs may produce identical bytes after NFKD normalization. Restore already mentions normalization.

**Evidence.** [Controls](evidence/interface.json), [vector cases 34–37](evidence/public_vectors.json), full editions lines 5449, 5453 and 7503. Search for “Every passphrase selects a different wallet”.

**Potential impact.** A spelling difference alone might be mistaken for a different wallet. A trailing space can still change the result.

**Recommended remediation.** Explain equivalence after normalization in both initial and reset text. Keep the actual mapping unchanged and retain the spacing warning.

**Acceptance criteria.** In both editions, check initial text and text after editing. Equivalent representations must agree and the selected trailing-space example must differ. Repeat published vectors.

**Independent verification.** Restore returned equal results for composed and decomposed test strings. The trailing-space case differed. Both Wallet Lab text states were observed.

**Remaining uncertainty.** This is a wording issue. No derivation error was established. Wallet Lab signing was not exercised.

## A06

**Disclose simulated device testing before selection** (BR-1)

| Field | Record |
|---|---|
| Severity · confidence | MEDIUM · High for the stated observation |
| Affected component | Expert launcher and hardware guidance |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | Accurate hardware support claims and the experimental-use restriction. |
| Developer response | Added simulation disclosures at entry and before device choices. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | VERIFIED for notice placement in the fixture. A08 remains BLOCKED. |

**Observation.** The prominent Expert tile names Ledger, Trezor and Keystone for mainnet signing. The simulation-only qualification appears in the text guide and later Wallet Lab instructions.

**Evidence.** [Launcher lines 136–140](../index.html#L136-L140), [guide lines 51–55](../START-HERE.txt#L51-L55), [controls](evidence/interface.json), Expert line 5453.

**Potential impact.** A reader could interpret a listed connection as demonstrated compatibility on their actual firmware and device.

**Recommended remediation.** State simulation-only status on the tile and at device selection. Tie any future compatibility claim to model and firmware evidence.

**Acceptance criteria.** Check both entry points. Require evidence from A08 before changing the qualification for any device.

**Independent verification.** The original tile lacked the disclosure. The later written guidance explicitly describes simulations.

**Remaining uncertainty.** No hardware malfunction was demonstrated. Actual device interoperability remains unknown.

## A07

**Explain resumable hiding and Wallet Lab exit** (BR-2)

| Field | Record |
|---|---|
| Severity · confidence | LOW · High for the stated observation |
| Affected component | All edition headers, mask dialogs and guide |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | Session privacy, explicit state transitions and accurate clearing claims. |
| Developer response | Clarified masking, resumption, Wallet Lab exit and expiry. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | Sampled controls passed. Native platform behavior, live drafts and erasure remain unverified. |

**Observation.** In ordinary views, Hide now followed by Resume restored a harmless marker without authentication. Manual hiding or Escape from the Wallet Lab menu returned to home after Resume. Tab switching has separate behavior.

**Evidence.** [Browser trace](evidence/browser.json), [dialog checks](evidence/interface.json), [guide lines 81–89](../START-HERE.txt#L81-L89). Full editions lines 3395 and 5453, Watch only line 816.

**Potential impact.** A person at the screen may resume the view. An operator expecting the same behavior everywhere may also lose a lab draft.

**Recommended remediation.** Describe temporary masking, unauthenticated Resume, lab exit, tab switching and Clear session separately. Advise clearing before leaving.

**Acceptance criteria.** Check marker retention, clearing, manual Hide, Escape, foreground changes and both idle boundaries on supported platforms. Avoid any memory erasure guarantee.

**Independent verification.** Ordinary, virtual idle and manual lab-menu cases reproduced. Clear removed the marker from current fields.

**Remaining uncertainty.** Heap copies, sleep, clipboard history and all software-account states remain outside this evidence.

## A08

**Qualify the documented Windows and device workflow** (BR-3)

| Field | Record |
|---|---|
| Severity · confidence | INFORMATIONAL · High for the stated observation |
| Affected component | Windows local files, browser permissions and peripherals |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | BLOCKED · Developer for evidence or proposed change. Auditor for independent retest. |
| Requirement or standard | Platform support, offline operation and device compatibility claims. |
| Developer response | Confirmed managed Chromium file restrictions. No Windows or device validation claimed. [Developer checkpoint](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772868679) |
| Implementation reference | None submitted. No correction verified. |

**Observation.** The documented entry point is a local file on Windows. This review used Linux Chromium with offline in-memory routes after managed browser policy blocked local navigation. Printer, camera and signing devices were unavailable.

**Evidence.** [Installation guide](../START-HERE.txt#L12-L21), [browser evidence](evidence/browser.json), [test method](tests/README.md).

**Potential impact.** Unverified browser, driver, permission or peripheral behavior may differ from the test environment during a critical workflow.

**Recommended remediation.** Define a supported platform matrix. Validate the exact extracted package on clean offline Windows systems with disposable fixtures and documented models.

**Acceptance criteria.** Record versions, exact hashes and outcomes for local startup, workers, interruption, permissions, camera shutdown, print, session behavior and each advertised device configuration.

**Independent verification.** Offline intercepted pages and simulated print layouts worked. No native Windows or physical verification is claimed.

**Remaining uncertainty.** The local navigation error was an environment constraint. It does not establish an application failure.

## B01

**Align the rehearsal policy with the interface**

| Field | Record |
|---|---|
| Severity · confidence | MEDIUM · High for the stated observation |
| Affected component | Historical R2.2 guide and Wallet Lab only |
| Reviewed version and commit | R2.2 ZIP `99e0cddbc32d6702711dffe67830788e0ddf83ad61416fadc22aeca55c7e08ae` · no implementation commit. Compared with 2.5.0 PC `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. |
| Status · next responsible agent | VERIFIED exclusion only · Developer to reopen before any reuse. |
| Requirement or standard | Consistency between user instructions, authorization boundaries and available actions. |
| Developer response | Rejected R2.2 for product use. [Documented disposition](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/c74bc28707675d72cfd0e614925e7b4af6782c02/development/README.md) |
| Implementation reference | No product port. PR #2 excludes this experiment. [Decision D06](DECISIONS.md). |

**Observation.** The auditor added a no-sign instruction to the experimental copy. Both original Wallet Lab menus still invited signing the Sepolia example. The original guide did not contain the new prohibition.

**Evidence.** [Historical experiment](evidence/historical-controls.json) compared with [original controls](evidence/interface.json). Review guide lines 42–44 and both full editions line 5453.

**Potential impact.** A tester might mistake operating guidance for a technical restriction and proceed further than intended.

**Recommended remediation.** Keep this experiment out of the product. If a preview-only edition is proposed, align its guide with a workflow that stops at preview.

**Acceptance criteria.** Document whether the concept is discarded. If retained, independently show that all paths stop before account unlock, device requests and signing.

**Independent verification.** The conflict was independently identified and reproduced on the archived experiment. The additional prohibition was absent from the original.

**Remaining uncertainty.** No signature or account unlock occurred. This item must not be reported as a baseline regression.

## B02

**Limit reuse of results after an identity mismatch**

| Field | Record |
|---|---|
| Severity · confidence | MEDIUM · High for the stated observation |
| Affected component | Expert and Workbench · Restore results and exports |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. Also present in the R2.2 experiment `99e0cddbc32d6702711dffe67830788e0ddf83ad61416fadc22aeca55c7e08ae`. |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | [Recovery card stop instruction](../release/recovery-card.html#L29-L31) and intentional disclosure requirements. |
| Developer response | Omitted result actions after mismatches and retained diagnostic rows. The retry rule applies within one form. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | VERIFIED for the fixture. Trusted pair failures stayed pending through removal, separate checks and rehearsal. Intentional corrections restored actions. |

**Observation.** A wrong first or second reference correctly produces a mismatch warning. Save public CSV and Reveal words remain visible and enabled. Derived address rows, QR affordances and the exports section remain present.

**Evidence.** [Original controls](evidence/interface.json), [both wrong-reference positions](evidence/comparison_states.json), [historical comparison](evidence/historical-controls.json) and [reproduction](tests/interface.py). Both full editions lines 3398 and 5449, “Full address mismatch”.

**Potential impact.** The user could reuse the wrong wallet record or expose material while attempting to diagnose the mismatch.

**Recommended remediation.** Preserve diagnostic comparisons. Withhold export and reveal actions pending correction or provide an explicitly limited diagnostic flow with equivalent protection.

**Acceptance criteria.** Test a wrong first and wrong second address separately in both editions. Check stale-result removal and controlled restoration of actions only after corrected verification.

**Independent verification.** Independent public-example checks repeated the first address in the second slot. Both buttons were visible and enabled on both builds. Neither action was activated. A follow-up tested either reference being wrong on the original. Editing cleared the rows and actions. A fresh correct pair matched in all four cases.

**Remaining uncertainty.** This is a user-error concern. No successful export, unauthorized disclosure or loss is asserted.

## B03

**Explain the second path and set-label origin**

| Field | Record |
|---|---|
| Severity · confidence | LOW · High for the stated observation |
| Affected component | Historical R2.2 creation and record prompts only |
| Reviewed version and commit | R2.2 ZIP `99e0cddbc32d6702711dffe67830788e0ddf83ad61416fadc22aeca55c7e08ae` · no implementation commit. Compared with 2.5.0 PC `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. |
| Status · next responsible agent | VERIFIED exclusion only · Developer to reopen before any reuse. |
| Requirement or standard | Consistency between recording and recovery instructions. Related original issues are A03 and A04. |
| Developer response | Rejected R2.2 for product use. [Documented disposition](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/c74bc28707675d72cfd0e614925e7b4af6782c02/development/README.md) |
| Implementation reference | No product port. PR #2 excludes this experiment. [Decision D06](DECISIONS.md). |

**Observation.** The revised screen asks for two recorded paths while allowing the user to select one. The revised settings sheet requests a set label without clearly distinguishing an operator-assigned label from authenticated metadata.

**Evidence.** [Historical experiment](evidence/historical-controls.json). Both experimental full editions lines 3397, 5449 and 5451. Revised settings sheet line 24.

**Potential impact.** Users may not know how to obtain the second path or might overtrust a self-assigned label.

**Recommended remediation.** If these concepts are reused, explain how to obtain a second address and assign a distinct private label consistently across records.

**Acceptance criteria.** Document rejection of the concept or demonstrate a first-time tester can follow both steps without prompting or treating labels as authentication.

**Independent verification.** The reviewer and follow-up selector check confirmed one remains selectable alongside the new two-address prompt. The label interpretation is a usability risk.

**Remaining uncertainty.** No human-factors study was conducted. Do not attribute the experiment-specific wording to the release.

## C01

**Preserve keyboard orientation after returning from Restore** (repository follow-up)

| Field | Record |
|---|---|
| Severity · confidence | IMPROVEMENT · High for the tested browser, limited for general usability |
| Affected component | Workbench and Expert home navigation |
| Reviewed version and commit | 2.5.0 PC · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port and platform evidence. Auditor for artifact retest. |
| Requirement or standard | [WCAG focus order guidance](https://www.w3.org/WAI/WCAG22/Understanding/focus-order.html) informs this suggestion. No conformance violation is asserted. |
| Developer response | Returned focus to Restore after the navigation reset. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |
| [Independent retest](RETEST.md) | Six keyboard cases passed in Chromium. Assistive technology walkthrough pending. |

**Observation.** At 320 CSS pixels, entering Restore with the keyboard focused the new heading. Browser Back returned to home with focus on the page body. Two Tab presses reached the Restore button again in both editions.

**Evidence.** [Navigation observations](evidence/navigation.json) and [public-view check](tests/navigation.py).

**Potential impact.** Someone navigating by keyboard may lose their place on returning to the home screen.

**Recommended remediation.** Restore focus to the originating control when appropriate, or choose a meaningful visible heading. Avoid restoring old secret inputs.

**Acceptance criteria.** Check keyboard-only navigation in both full editions at narrow and desktop widths. Back gives a predictable visible focus target and logical next Tab without reviving the previous input. Include an assistive technology check.

**Independent verification.** Repeat Chromium observations agree on both editions. Forward entry and the next Tab to format worked. No keyboard trap was observed.

**Remaining uncertainty.** Only one headless Chromium environment was sampled. A nonempty computed name does not establish a useful accessible name. Screen readers, other browsers and mobile hardware are untested.

## C02

**Match the Restore label to the selected format**

| Field | Record |
|---|---|
| Severity · confidence | LOW · High for the reproduced label inconsistency |
| Affected component | Expert and Workbench · Restore hexadecimal and binary input |
| Reviewed version and commit | PC 2.5.0 · `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd` |
| Status · next responsible agent | OPEN on PC · Developer for source port. Auditor for artifact retest. |
| Requirement | Input instructions and the accessible name should describe the selected format. |
| Developer response | [Reported the inconsistency](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7773274731) and supplied format-specific text. |
| Implementation reference | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · in memory only |

**Observation and impact.** Selecting hexadecimal or binary retains “single spaces between words” in the visible and accessible Restore label. Someone following it could add separators and have a valid backup rejected. No incorrect derivation was observed.

**Evidence.** [Original and fixture observations](evidence/retest/guidance.json) and [test](tests/review_guidance.py).

**Recommended remediation and acceptance criteria.** Explain the allowed digits and the no-separator rule in each raw mode. Return to the spacing instruction in word mode. Clear the old input on each switch, offer QR only for words and check that equivalent public inputs yield identical addresses.

**Independent verification.** VERIFIED in the fixture. All six format transitions passed, with both visible labels and accessible names checked. The original showed word spacing advice in all four raw-mode checks.

**Remaining uncertainty.** Native screen-reader announcements and user comprehension have not been tested.

## C03

**Conflicting instructions about signing and device use** · MEDIUM · OPEN · High confidence in the wording conflict

**Scope and evidence.** Experimental PC Build 1 at `96ba0e57d13d3869b6ee3e76fa11233689cbba96`. The [package check](evidence/experimental-1/launcher.json) confirms the first-run note prohibits connecting a device or signing (EXPERIMENTAL.txt lines 4–5). Line 15 refers to START-HERE.txt. That guide directs the reader into device and signature workflows at lines 61–74. The launcher says “Sign on Sepolia only” at index.html line 143. This is a new packaging conflict, separate from B01 on R2.2.

**Requirement and impact.** The experimental testing boundary should be clear at every entry point. A tester following the guide could believe that signing or connecting a test device is permitted. No device interaction or signature was attempted. The observation concerns instructions and does not establish an unintended transaction.

**Remediation and acceptance.** Make the launcher, first-run note, guide and edition entry points consistent. Direct testers to the built-in public example. Separate any capability descriptions from permitted tests. If the package promises technically restricted operation, independently demonstrate those restrictions before making the claim. Recheck all entry paths on the next ZIP.

**Disposition.** Auditor reproduced the conflict and [notified the developer](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7777467552). No revised implementation verified. Developer owns clarification and correction. Auditor owns the retest.

## C04

**Build 1 cannot be identified by its visible version badge** · IMPROVEMENT · OPEN · High confidence for the launcher

**Scope and evidence.** Experimental PC Build 1 at `96ba0e57d13d3869b6ee3e76fa11233689cbba96`. The [packaged and original launcher](evidence/experimental-1/launcher.json) both show “v2.5.0” and “Experimental” at index.html lines 108–109. EXPERIMENTAL.txt lines 17–19 and the [developer README](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/96ba0e57d13d3869b6ee3e76fa11233689cbba96/experimental/README.md) explain that retaining these labels preserves the reviewed outputs.

**Requirement and impact.** A tester should be able to identify the reviewed version when reporting a result. The current badge alone can lead to testing the original by mistake. The folder, note, exact digest and warning text still allow identification. No cryptographic assurance is inferred from a label.

**Remediation and acceptance.** Give future builds a visible, unique identifier on the launcher and edition pages. Verify it agrees with the package name and review record in a side-by-side check. Preserve Build 1 and supply new hashes for revised pages.

**Disposition.** Auditor confirmed the duplicate badge. Developer owns the next build identifier. Recheck any change independently. No user study or updated artifact was available at this checkpoint.
