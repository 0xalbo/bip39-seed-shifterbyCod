# Independent Windows audit • Flexible Dice R2

**All three editions are HELD FOR CORRECTIONS.** All 361 assignments were attempted. After adjudication, 316 passed, 27 failed and 18 remain blocked. The failures describe two reproducible problems. A denied digital copy can outlive a mask, and keyboard focus can be lost after Resume. The three original Windows corrections and all 54 prior PC assignments passed within their defined scope.

## Test identity and scope

Flexible Dice R2 • Seed Shifter 2.5.0 PC • independent Windows run 20261220T032313Z UTC

Repository 0xalbo/bip39-seed-shifterbyCod • GitHub ID 1499285542
- Application commit 839330e935d093db5f196897c529baff2c8e2969
- Audit handoff 99d3b3a6aff5ef1419459fd364e0dc108643b77c
- Comparison only • previous Windows results 8004d9a56248ce22cdcf907c4893db52220f4e95

| Official package | Members | SHA-256 |
| --- | --- | --- |
| Combined | 258 | 9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35 |
| B2 Classic | 84 | 9075269ac0f228efe62248f8868933a2b6ff814ffa2a6e14c316b79bbee591d4 |
| B3 Lite | 84 | 73ef1162d83096cacc3f01a57e26acf6676b59529120270ef66154486e35de75 |
| B4 Pro | 84 | 43974eb6de3cbf7d2e6cbbc826d892b156c7b919758e075b88469462f8cd7a24 |

Direct GitHub inputs. Confirmed ancestry and no intervening change to the application distribution or its ZIPs. Before and after the tests, 524 R2 tracked files, archive CRCs, member identities, digests, nested copies, extraction trees and the extra Unicode copy agreed. All four ZIPs retained the hashes above. No edits to the application. See the evidence for rebuilding and verification limits.

Windows 11 Pro 10.0.26300, AMD64, en-US input 0409, 1920 × 1080, 96 DPI at 100%, dark Windows app preference. Installed on the active Windows host, no auditor-created VM. No common VM model signature, physical topology unverified. Brave 159.1.101.67 (Chromium 159.0.8154.113) and Microsoft Edge 159.0.4402.55. Separate clean local profiles, sandbox enabled, sync, extensions, autofill and password saving disabled by launch settings. Sessions used browser-level isolation on a connected shared host. Browser work sampled zoom 100%, 125%, 150% and 200%. Live speech, display changes and verified physical disconnection remain open.

## First attempt

| Edition | Rows | Pass | Fail | Blocked | Not run | N/A | Coverage | Offline practice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B2 Classic | 116 | 93 | 5 | 18 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |
| B3 Lite | 117 | 94 | 5 | 18 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |
| B4 Pro | 128 | 104 | 5 | 19 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |
| Total | 361 | 291 | 15 | 55 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |

## Final adjudication

| Edition | Rows | Pass | Fail | Blocked | Not run | N/A | Coverage | Offline practice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B2 Classic | 116 | 101 | 9 | 6 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |
| B3 Lite | 117 | 102 | 9 | 6 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |
| B4 Pro | 128 | 113 | 9 | 6 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |
| Total | 361 | 316 | 27 | 18 | 0 | 0 | PARTIAL | HELD FOR CORRECTIONS |

158 assignments have repeat records. The CSV retains the first outcome and the last decision in Repeat where applicable. The 55 first blocks comprised 18 environment gaps, 24 native preview gaps, 12 digital tab preconditions and one duplicate-event recorder. Native repeats resolved all 24 previews. The corrected tab recorder resolved the Split row. The 12 digital repeats exposed the separate copy defect. All 15 first failures persisted. No assignment was discarded.

The 27 failed rows are 12 digital masking cases and three related SRC-03 reviews for one privacy issue, plus 12 QR focus cases. The six broader WIN-02 rows retain their missing speech and traversal obligations separately. No evidence dates these problems to a specific release. R1 used a smaller inventory. Raw fail totals cannot establish a regression.

### Breakdown

P/F/B gives pass, fail and blocked counts. Both remaining statuses are zero everywhere. Each table partitions the same 361 assignments.

| Browser | Rows | First P/F/B | Final P/F/B | Repeated |
| --- | --- | --- | --- | --- |
| Static | 13 | 10/3/0 | 10/3/0 | 6 |
| Brave | 174 | 141/6/27 | 153/12/9 | 72 |
| Edge | 174 | 140/6/28 | 153/12/9 | 80 |

| Surface | Rows | First P/F/B | Final P/F/B | Repeated |
| --- | --- | --- | --- | --- |
| Package | 13 | 10/3/0 | 10/3/0 | 6 |
| Launcher | 12 | 12/0/0 | 12/0/0 | 0 |
| All pages | 18 | 0/0/18 | 0/0/18 | 18 |
| Recovery card | 6 | 0/0/6 | 6/0/0 | 6 |
| Wallet record | 6 | 0/0/6 | 6/0/0 | 6 |
| Watch only | 12 | 12/0/0 | 12/0/0 | 0 |
| Expert | 154 | 135/6/13 | 142/12/0 | 68 |
| Workbench | 140 | 122/6/12 | 128/12/0 | 54 |

| Package coverage | Rows | First P/F/B | Final P/F/B | Repeated |
| --- | --- | --- | --- | --- |
| Both and source | 13 | 10/3/0 | 10/3/0 | 6 |
| Both | 108 | 102/0/6 | 102/0/6 | 84 |
| Combined Unicode | 6 | 6/0/0 | 6/0/0 | 0 |
| Combined | 234 | 173/12/49 | 198/24/12 | 68 |

## Independent decisions

| Record | Verdict | Observation |
| --- | --- | --- |
| ADD-SPLIT-MASK | PASS | 12/12 Split assignments. Both lengths, independent disclosure order, QR retirement, reconstruction, real idle and Clear agreed. |
| EX-ROLL-REVIEW | PASS | 12/12 rows. Zero stale confirmation reviews in 48 controlled completions. Physical and hybrid each repeated twice per configuration. |
| ADD-REST | PASS | 4/4 Classic and 8/8 newer controls. Guidance now matches separate rehearsal and trusted retry behavior in both copies. |
| R2-DIGITAL-MASK | PARTIAL FIX / FAIL | The original batch and last face stay covered on Resume. Explicit masking of the manual fallback fails in 12/12. |
| R2-AX-01 | PARTIAL FIX / FAIL | Direct reveal and dismissal work. Resume focus fails in 12/12. Live speech unverified. |
| PC-01 | PASS 12/12 | Rejected replacements retained entries with deliberate resolution required. |
| PC-02 | PASS 2/2 | B4 Expert replay present on both routes. Cleared shortcut starts blank with inspection unavailable. |
| PC-03 | PASS 2/2 | Only matching nonempty confirmations counted. |
| PC-04 | PASS 12/12 | Strict UTF-8, single leading signature and size boundaries held. |
| PC-05 | PASS 12/12 | Legacy, ordinary Restore and generated views remasked. QR dismissal, Clear and actual idle passed for concealment. |
| PC-06 | PASS 2/2 | Literal short-record warnings and boundaries held through Create and both replay paths. |
| PC-07 | PASS 12/12 | ASCII minus, linked hint, signed limits, copy mock, both bases and inverse checks agreed. |

### EX-DIGITAL-MANUAL • Medium • New local disclosure finding

B2 Classic, B3 Lite and B4 Pro, Expert and Workbench, installed Brave and Edge. The primary Resume correction works. A denied digital copy can leave the same record readable in a second field after an explicit mask or the end of the timed review.

1. Use an empty disposable practice run, digital Create and the 12-word setting with a 55-roll test batch. Use a local clipboard mock that rejects the request and never touches the OS clipboard.
2. Hide, Resume and deliberately show the digital rolls. Request and confirm Copy. Once the manual field appears, choose Mask digital rolls.
3. Separately hold the mock response and reject it after masking, or after the primary review expires. For a timed control, reject ten seconds after Show and inspect at 31, 39 and 42 seconds. Compare in memory and discard the values.

Expected all copies and pending disclosures to retire together. In 24/24 immediate trials the main history and face disappeared while the manual field still rendered the entire matching record, also present in the accessibility snapshot. A late denial after mask, a late denial after timeout and a previously opened field surviving timeout each reproduced in 12/12 controlled trials. Cancel, full Hide and Clear before a delayed denial prevented reappearance in 36/36 controls. In 12 additional wall-clock trials the primary view cleared at 30.005–30.019 seconds. The secondary view was readable at 31 and 39 seconds and gone at 42 seconds. It cleared at 40.008–40.037 seconds, about 10 seconds after the primary mask in this setup.

Evidence IDs W003, W099, W196 and W338–W349. A nearby observer or accessibility client could still read material the user had just covered. This was a local display issue. No real clipboard transfer, network disclosure or incorrect wallet output was demonstrated. The manual view does expire on its own. There is no equivalent independent R1 measurement for dating the defect.

Use one disclosure lifetime for primary and manual views. On masking or expiry, remove the fallback value and selection, close pending confirmation and invalidate late completions. Require fresh disclosure before any new manual field. Preserve the underlying batch for intentional review. Recheck immediate and delayed denial, cancellation, backgrounding, expiry, re-reveal and Clear in all twelve combinations, including both accessible and visible output and a real-time repeat.

### R2-AX-01 • Low • Incomplete focus restoration

All three editions and both installed browsers. Affects Expert and Workbench. The related Escape path also affects Watch only.

1. In a public example, use the keyboard to open a full QR warning and deliberately reveal. Verify focus moves to Close. Use Tab to reach Hide now, then Enter to hide. Press Enter on Resume.
2. Compare with direct Close, Escape from the QR dialog, and cancellation before reveal. Separately press Escape from an ordinary Restore input or the empty Watch only field and then activate Resume. Compare the header Hide now button.
3. After 0.5 seconds and again on a fresh Legacy trial after 1.25 seconds check the active element, visibility, name and whether disclosure returned.

Expected a visible, useful named control, with sensitive content still concealed. All 72 QR Hide and Resume paths across six flows per configuration left focus on the document body. All 12 longer Legacy repeats agreed. Direct Close, Escape from QR and cancellation restored named controls in 216/216 combined checks. Reveal focused Close in 216/216. The separate non-QR control lost focus after Escape and Resume in 18/18, while header Hide and Resume restored the header control in 18/18. No return of covered content was observed on these paths.

Evidence IDs W350–W361 and supplemental EX-RESUME-INPUT. This loses keyboard position and can disorient a user. It does not establish a keyboard trap or actual Narrator speech. The developer's direct-dismissal results agree. The additional route remains defective, with no basis here to date its introduction.

After restoring the active screen, choose a surviving visible named target in the restored region, falling back to a safe header button. Move focus only after the destination is available and interactive. Never trigger a reveal. Recheck cancellation, Close, Escape, full Hide and Resume in all six QR flows, ordinary inputs, blank Watch only, replaced openers and repeated re-entry. Verify actual speech on an isolated Windows station.

## Native work still open

All twelve inherited obligations remain blocked. The old ID is a cross-reference only. Both products independently passed all six WIN-01 Windows path rows. All six WIN-03 rows remain blocked by shared display limits. Effective browser zoom measurements and native preview checks succeeded. Menu readings and a separate physical scale sweep remain outstanding.

| R2 | R1 | Edition | Browser | Case | Result | Missing |
| --- | --- | --- | --- | --- | --- | --- |
| W009 | E009 | B2 | Brave | WIN-02 | BLOCKED | Narrator and exhaustive traversal |
| W010 | E010 | B2 | Edge | WIN-02 | BLOCKED | Narrator and exhaustive traversal |
| W013 | E013 | B2 | Brave | NET-01 | BLOCKED | Physical disconnect and independent attempt tracing |
| W014 | E014 | B2 | Edge | NET-01 | BLOCKED | Physical disconnect and independent attempt tracing |
| W105 | E105 | B3 | Brave | WIN-02 | BLOCKED | Narrator and exhaustive traversal |
| W106 | E106 | B3 | Edge | WIN-02 | BLOCKED | Narrator and exhaustive traversal |
| W109 | E109 | B3 | Brave | NET-01 | BLOCKED | Physical disconnect and independent attempt tracing |
| W110 | E110 | B3 | Edge | NET-01 | BLOCKED | Physical disconnect and independent attempt tracing |
| W202 | E202 | B4 | Brave | WIN-02 | BLOCKED | Narrator and exhaustive traversal |
| W203 | E203 | B4 | Edge | WIN-02 | BLOCKED | Narrator and exhaustive traversal |
| W206 | E206 | B4 | Brave | NET-01 | BLOCKED | Physical disconnect and independent attempt tracing |
| W207 | E207 | B4 | Edge | NET-01 | BLOCKED | Physical disconnect and independent attempt tracing |

Use a dedicated disposable Windows test station with clipboard history and sync disabled. Arrange physical isolation before launch and approved independent DNS, failed connection, browser and OS event observation. Repeat live local Narrator, keyboard and visual states, browser menu zoom and Windows scale independently. Do not change a shared host. Recheck the two findings against a newly pinned build and rerun the entire inventory.

## Edition recommendations for disposable offline practice

- **B2 Classic • HELD FOR CORRECTIONS.** Literal and consecutive reference behavior agreed with the corrected instructions. Both shared defects remain.
- **B3 Lite • HELD FOR CORRECTIONS.** The reduced feature set and newer reference controls matched the documented scope. Digital copy and Resume are still affected.
- **B4 Pro • HELD FOR CORRECTIONS.** Flexible Expert and fixed Workbench controls passed their separate conversion and replay cases. Both forms retain the shared defects.

These judgments cover experimental public disposable examples only. No certification, real-funds assurance, entropy assessment or hardware compatibility claim. Real credentials, private-key inspection, unlocking, Wallet Lab execution, devices, cameras, transactions, signing and broadcasting stayed outside runtime testing.

## Evidence map

[COVERAGE.csv](COVERAGE.csv) preserves every assignment and initial observation. [EVIDENCE.md](EVIDENCE.md) contains source review, comparison counts, page and timer tables, native worksheet summaries, follow-up tests and the W001–W361 case records. [SHA256SUMS](SHA256SUMS) covers those files and this report. Public records omit test values, raw logs and local identifiers.
