# Flexible Dice R3 • Developer report

**B2 Classic, B3 Lite and B4 Pro are ready for independent Windows retesting.** The status of native Windows review is pending. These packages remain unsigned, experimental and limited to offline practice with disposable public examples. No independent approval, release recommendation or real-funds assurance is implied.

R3 looks familiar because the work focused on what happens when copying rolls fails, the review expires, or a keyboard user returns from a hidden screen. R2 could keep a selected copy readable after its main display went blank. A separate path lost focus after Resume. Both were reproduced and corrected. We also corrected the physical and hybrid copy timer and a low-contrast control on the paper guides. No conversion, replay, word list, derivation, signing, feature-set or edition rules were intentionally changed. The separate dice preview and online broadcaster are outside this distribution and audit.

## Identity and retrieval

Public GitHub project [0xalbo/bip39-seed-shifterbyCod](https://github.com/0xalbo/bip39-seed-shifterbyCod), ID 1499285542. All four downloads are pinned to [R3 application commit 4f197b7e4a10f761404bb6fdd7c198e1f6a76310](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/4f197b7e4a10f761404bb6fdd7c198e1f6a76310). Record the separate [audit handoff](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r3-windows-audit/R3) revision when retrieving the kit. The handoff adds evidence and instructions only. Verify the application tree and four ZIPs against the application commit. Use [SHA256SUMS.txt](SHA256SUMS.txt) for this folder and [the full manifest](../SHA256SUMS) for the handoff.

| Application | SHA-256 |
|---|---|
| [All three editions](Seed-Shifter-Flexible-Dice-R3-All.zip) | `18d93031b8293e797d63eb1a5d79131f5a497c39881b7848160c5ec0f1d0e728` |
| [B2 Classic](Seed-Shifter-B2-Classic-R3.zip) | `4484a5e4142712be683686f2d7dc0881455e81f132cc2653a21f7f99791254b6` |
| [B3 Lite](Seed-Shifter-B3-Lite-R3.zip) | `419cb75519465f1543b760eade0a4e15da344f00ea026b546b4144296166044c` |
| [B4 Pro](Seed-Shifter-B4-Pro-R3.zip) | `f83e73f5887a53ef8e24cb4e82156ba63e45b5ac3e6146161bb6367c94a144fa` |

The reference is R2 application `839330e935d093db5f196897c529baff2c8e2969`, R2 handoff `99d3b3a6aff5ef1419459fd364e0dc108643b77c` and [independent Windows run 20261220T032313Z](../../R2/windows/results/20261220T032313Z/REPORT.md) at `627ff956a4af7cb658324a940c06071340eceae5`. The full [R2 ZIP identities](../../R2/downloads/SHA256SUMS.txt) and [three independent evidence checksums](../../R2/windows/results/20261220T032313Z/SHA256SUMS) matched. R3 uses guarded edits to those distributed application bytes because original pre-bundle source and release build provenance are unavailable.

Two clean builds on Python 3.12.14 with zlib 1.3.2 and one on Python 3.13.5 with zlib 1.3.1 agreed byte-for-byte on Linux. A fresh GitHub clone and direct ZIP retrieval matched. [Verification](../evidence/results/integrity.json) covers 258 combined members, 84 per standalone, three identical nested downloads, CRCs, local references, 252 launcher pins, 19 R3 page titles, 48 policy hashes and 225 unchanged notice files. Of the 258 members, 228 are byte-identical to R2. [Static comparison](../evidence/results/static.json) confirmed all 23 embedded worker body digests unchanged. Explicit archive metadata addresses the Windows creator-field discrepancy. Windows reproduction remains open.

## How to interpret the results

The [developer worksheet](../evidence/results/DEVELOPER-COVERAGE.csv) and [evidence map](../evidence/results/EVIDENCE-INDEX.csv) retain assignment identities. The browser field names the future Windows target. The observed field identifies the actual Linux engine or static assessment. PASS applies only to the defined developer equivalent. Chrome for Testing, Chromium, Firefox and WebKit are not installed Windows Brave or Edge. The [independent sheet](../windows/COVERAGE.csv) starts with all 403 rows NOT RUN. The [testing guide](../evidence/HARNESS.md) explains scope, overlap, first attempts and reproduction.

| Developer scope | Assignments | First PASS | First FAIL | First BLOCKED | Final PASS | Final FAIL | Final BLOCKED |
|---|---:|---:|---:|---:|---:|---:|---:|
| B2 Classic | 130 | 118 | 0 | 12 | 120 | 0 | 10 |
| B3 Lite | 131 | 118 | 1 | 12 | 121 | 0 | 10 |
| B4 Pro | 142 | 129 | 2 | 11 | 132 | 0 | 10 |
| All | 403 | 365 | 3 | 35 | 373 | 0 | 30 |
| Inherited subset | 361 | 337 | 0 | 24 | 337 | 0 | 24 |
| Added subset | 42 | 28 | 3 | 11 | 36 | 0 | 6 |

Both developer stages had zero NOT RUN and zero N/A. The last two lines partition the total. **Coverage is partial.** Of the 316 R2 Windows passes, 310 have passing R3 developer equivalents. The six Windows path cases still need native execution. All 27 formerly failing assignments passed their developer equivalents. All 18 earlier environmental blocks remain open. This comparison cannot establish that all 316 Windows successes carry over.

### First attempts and outstanding evidence

- W370 and W371 initially failed a standalone B4 Expert expectation. A method change after a previous mask covered the record again. The first driver expected the initial draw behavior. Of 324 assertions, 288 passed. The corrected test requires the stronger concealment and checks that a deliberate Show recovers the unchanged batch. All 360 passed on unchanged application files. W370 passed and W371 remains blocked on the trusted tab control.
- W398 initially failed the declared elapsed timing range in B3 Workbench. Hybrid first-entry closure occurred at 31.579 seconds, past the 31.5-second test ceiling. All 24 had cleared by follow-up. Under lower load all 24 passed unchanged, including that case at 30.006 seconds. Two adjacent timer controls cannot establish why the original dispatch was late. Browser deadlines do not guarantee that the screen repaints exactly on time.
- W393, W395, W397, W399, W401 and W403 were initially blocked at Firefox startup. An isolated repeat completed the same review scenarios. The [physical review record](../evidence/results/secondary/ATTEMPTS.md) preserves the empty attempt, outlier and repeats.
- W363, W365, W367, W369, W371 and W373 retain the second-engine trusted tab gap. Playwright Firefox and WebKit produced no genuine hidden transition on 12 controls each. Synthetic blur worked but cannot replace the event. The separate Chrome for Testing tab and minimize controls passed 24/24. The [digital test notes](../evidence/tests/digital/README.md) include setup issues, the first observer teardown error, corrected timing design and all measured delays.
- The remaining 24 are the six native WIN-01 file and Unicode paths and **all 18** prior Windows obligations. See the [individual register](../R2-TO-R3-FINDINGS.md) for the six live Narrator and keyboard cases, six actual zoom and Windows scaling cases and six physical disconnection and independent network monitoring cases. Repeat native A4 and Letter previews on R3. No host setting was changed.
- Additional failures and interruptions in setup, presentation, pilots and timing probes remain with their suite records. Presentation captured 1,894 of 2,370 observations initially and all 2,370 after repeats. Firefox initially stalled. One Chromium keyboard trial timed out. Direct menu zoom could not be confirmed. The initial system browser refused a local page by policy. Separate developer engines did not apply the requested zoom changes. Three Watch-only fields at 320 pixels need manual usability review. [Presentation evidence](../evidence/results/visual/VISUAL-RESULTS.md) separates emulation from native obligations.

## What changed and how it was challenged

The [findings register](../R2-TO-R3-FINDINGS.md) gives severity, reproduction, source lines and outstanding tests. The independent R2 review exposed two gaps in earlier developer conclusions. Testing the primary output missed a secondary disclosure. Testing QR Close missed a different Resume handler. Neither success established the broader property.

| Finding | R2 control | Packaged R3 observation |
|---|---|---|
| EX-DIGITAL-MANUAL • Medium | All 18 timed controls exposed the selected manual copy after masking. | The same deadline now governs history, last face, selection, warning and late completion. All 36 combined and standalone controls retired both views together. No fallback at 31, 39 or 42 seconds. All 612 elapsed assertions and 1,509 controlled checks passed. |
| R2-AX-01 and EX-RESUME-INPUT • Low | Per engine 15/24 returns lost focus after the cover. Direct header controls worked. | Focus is restored explicitly after the main region is available. 7,524 combined checks, 2,415 standalone checks and 49 extra timing checks passed. All 396 combined Resume cycles reached safe buttons. All 63 late sampling cases were resampled. No speech inference. |
| EX-ENTRY-MANUAL • Medium | Copy denial extended first and second physical and hybrid reviews in 24/24 controlled cases. | The original deadline now survives the copy request and denial. 144/144 controlled scenarios per engine on three engines. See the real-time outlier above. |
| EX-GUIDE-EDGE • Low | The paper guide theme control lost its border in 24/48 System cases. | Visible accent fallback. All 48 passed. |
| EX-VERSION, EX-TRANSITION and EX-PACKAGING | Narrow launchers hid the marker. Transition frames had temporary contrast flags. ZIP creator depended on operating system. | Compact marker, affected color fades removed, metadata fixed. All 95 page and width probes, 40 launch states and clean builds agreed in measured scope. |

One supplemental case, **EX-DETACHED-TEXT**, warrants future hardening. Five fixed generators can leave primary text on old disconnected elements held by instrumentation after synthetic batch rejection. R2 and both R3 layouts reproduced it. No connected, selected, accessible or restorable UI copy was found. Garbage collection is not secure erasure. We left that behavior unchanged and requested independent review. **EX-WATCH-VIEWPORT** similarly remains a manual review observation. The top and outline of the three partly visible textareas were reachable. No confirmed inaccessible editor was identified.

## Regression and reliability

The [48 final broad driver invocations](../evidence/results/broad/README.md) passed on the first completed attempt and required no repeat. 19,834 named assertions on combined files and 5,128 on standalone files give **24,962** in this suite only. The separately targeted pilot passed 5,142 assertions after two launch setup interruptions. Earlier pilot files and timings are preserved separately. Counts below overlap the suite or represent other probes. Do not add them to assignment totals.

- All **54 PC rows** passed developer equivalents. PC-01 replacement retention, PC-02 recovery shortcuts, PC-03 confirmation counts, PC-04 UTF-8 markers and file limits, PC-05 concealment, PC-06 short-record warnings and PC-07 signed shifts. The combined PC drivers passed 1,344 named checks.
- ADD-SPLIT-MASK, EX-ROLL-REVIEW and ADD-REST passed their equivalent cases. The broad test included 120 independent split reconstructions and 72 QR comparisons. No stale confirmation remained across 48 controlled replacements. Primary digital hiding and direct QR dismissal remained intact. The two broader fixes above are new.
- Each layout passed 4,456 recovery and exploration checks including 3,502 independent public path and address matches. Confirmed the English list of 2,048 words, numbering conventions, words-only mode, public Watch rows, binary and hex formats, passphrase normalization, deterministic methods, all five lengths, malformed data and stale output handling within the tested paths. Creation covered 278 examples including 158 deterministic comparisons. QR checks included 108 independent decodes, 108 reimports, 24 Legacy decodes and 96 image controls.
- The [supplemental suites](../evidence/results/secondary/validation.txt) passed 265 historical checks. Seven additional jobs agreed between combined and standalone installations. No firmware compatibility or statistical randomness claim follows.
- Real elapsed [idle checks](../evidence/results/idle.json) passed 12/12. After an actual Extend or Resume reset, all six Expert and Workbench pages retained drafts at 594 seconds, covered them at 606 and 894 seconds and returned home cleared by 906 seconds. Observations continued through 915 seconds. These are brackets around the deadlines. All 18 [direct visibility trials](../evidence/results/visibility-real.json) observed real hidden transitions, restoration and continued masking.
- Chromium and WebKit each completed 36 Unicode-path navigation checks and six ZIP download comparisons. Chromium, Firefox and the extra Chrome run recorded 81 page states each with zero observed external attempts, responses, sockets, canary logs, unexpected prompts or exceptions. Chromium service-worker enumeration returned InvalidStateError or SecurityError. Registration remains unknown there. Nine [same-profile restart controls](../evidence/results/restart.json) found no test marker after Clear, reload and relaunch. Physical isolation and all host traffic remain unverified.

[Methods and exact versions](../evidence/HARNESS.md) include Chromium 153, WebKit 26.6, Firefox 155, Node 24.22.3, Playwright 1.63.0 and Python 3.12.14. The offline [reference tests](../evidence/tests/broad/README.md) use independent English list and checksum, public Bitcoin and Ethereum, QR and recovery implementations. Internal round trips alone are weaker evidence. [Static boundaries](../evidence/REVIEW.md) and [rebuilding](../evidence/REBUILD.md) explain exactly what these results cannot establish.

## Developer dispositions

- **B2 Classic — READY FOR INDEPENDENT WINDOWS RETEST — R3.** Preserve literal Classic formatting, consecutive reference rows and blank paper guides. Recheck all 130 assigned rows.
- **B3 Lite — READY FOR INDEPENDENT WINDOWS RETEST — R3.** Preserve the reduced feature set and newer reference behavior. Independently repeat the late hybrid review and all 131 assigned rows.
- **B4 Pro — READY FOR INDEPENDENT WINDOWS RETEST — R3.** Keep flexible Expert and fixed Workbench behavior distinct. Retest method changes after masking and all 142 assigned rows.

Start with the [full independent auditor instructions](../WINDOWS-AUDITOR.md). Use both package paths and both installed browsers. Preserve every first attempt, provide separate recommendations and publish one sanitized additive results commit only to the designated branch. The independent auditor alone decides the outcome.
