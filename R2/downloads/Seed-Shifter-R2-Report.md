# Flexible Dice R2 · developer verification report

**READY FOR INDEPENDENT WINDOWS RETEST — R2**

B2 Classic, B3 Lite and B4 Pro are separate experimental offline practice candidates. The three reported R1 defects and two additional defects were reproduced, corrected and verified by the developer. No known unresolved application failure remains in the tested scope. **Independent R2 verification is pending for all editions.** No change to the approved or historical applications, no merge, no published release and no permission changes.

## Candidate and changes

The application commit is [839330e935d093db5f196897c529baff2c8e2969](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/839330e935d093db5f196897c529baff2c8e2969). Repository 0xalbo/bip39-seed-shifterbyCod, GitHub ID 1499285542. Seed Shifter 2.5.0 PC, Flexible Dice R2, unsigned. The audit branch adds the evidence and handoff to this exact application commit. The results branch starts from the same handoff.

| Edition | What changed | Preserved distinction |
|---|---|---|
| B2 Classic | Four shared UI fixes, corrected retry instructions and R2 labels | Consecutive references, literal comparison and blank paper forms |
| B3 Lite | Four shared UI fixes and R2 labels | Recovery improvements, no Wallet Lab, supported reference selection |
| B4 Pro | Four shared UI fixes and R2 labels | Flexible Expert dice, replay options and the fixed-count Workbench |

All three editions received versioned application titles and guide updates. [Changelog](../CHANGELOG-R2.md) · [Traceability and risk by finding](../R1-TO-R2-FINDINGS.md) · [Provenance and commands](../evidence/REBUILD.md).

## Round 1 · establish and reproduce

The input was the Flexible Dice R1 ZIP from application commit `a7a49654663b54a4d977cce6be1fd4705f494e8b`, SHA-256 `a41c6554b4d078de5c8ae1e8cedfd08812fc0cd9ce9750c4517489722781ad0e`. The R1 handoff at `6a2b09d27ba17c3162635771199dbdb2309b00fb` and [independent Windows results](../../R1/windows/results/20261220T014456Z/REPORT.md) at `8004d9a56248ce22cdcf907c4893db52220f4e95` preserve the same inputs. The R1 download list, 99 evidence entries, ten fixtures, three results files and application trees were checked. Only Flexible Dice was exercised.

The R1 auditor recorded 241 PASS, 11 FAIL and 49 BLOCKED initially. Adjudication gave 285 PASS, four failed assignments covering three findings and 12 BLOCKED. The following developer observations use disposable samples on Linux.

| Defect | Reproduction and cause | Change and packaged verification |
|---|---|---|
| ADD-SPLIT-MASK · Medium | Original words, shown shares, transcriptions and reconstruction inputs returned after Resume. Session masking missed retained field state. | Conceal drafts and disclosures independently, dismiss QR, preserve intentional edits and require fresh reveal. 6,258 final assertions, 120 independent reconstructions and 72 independent QR decodes. |
| EX-ROLL-REVIEW · Medium | A pending replacement could finish after a review was opened. The previous review survived 48/48 replacement trials. | Refresh invalidates the active review, timer and pending copy. 0/48 stale trials in R2 and 1,058/1,058 physical and hybrid checks. |
| ADD-REST · Low | Classic described the trusted retry rule for rehearsal too. Eight of eight B2 wording trials disagreed while the actual guard held. | Correct the guide. Rehearsal retries need a fresh pair together. A failed trusted pair needs a fresh matching trusted pair. Eight B2 trials and eight B3/B4 controls passed, 848/848 assertions including 424 Classic. |
| R2-DIGITAL-MASK · Medium | Prior digital rolls and the last face returned after Resume in 12/12 combinations. | Remask both, keep prior digits concealed on append and allow a new timed review. 204/204 assertions. |
| R2-AX-01 · Low | Removing the active QR control lost keyboard focus in all 72 reveal sequences. | Focus Close, restore a safe control on dismissal and avoid automatic rereveal. 72/72 reveal and dismissal sequences passed. |

The two new severities are developer assessments. The fixes do not establish memory erasure, revoke a completed clipboard write or make a local session access-controlled. Anyone with access to the browser may resume. Native focus behavior needs a separate check.

## Round 2 · targeted developer repeats

Chromium passed 2,724 Split assertions. The roll review repeat saw no stale review in 48 trials. Both browsers agreed with the corrected Classic guidance and its controls. Additional digital and focus tests repeated the initial failures against the corrections. All seven prior corrections passed 672 focused Chromium assertions. The correction stage preceded final packaging. See the [harness notes](../evidence/HARNESS.md) for the earlier interrupted file test, browser policy restrictions, concurrent input failures and driver adjustments. No release-byte change was made to obtain a passing repeat.

## Round 3 · final ZIP validation and counting

**These are developer coverage judgments on Linux.** The [developer CSV](../evidence/results/DEVELOPER-COVERAGE.csv) retains the original Browser field only as the Windows assignment key. Every observation identifies its actual method. The [evidence index](../evidence/results/EVIDENCE-INDEX.csv) maps each D number to its R1 E number, method, first result, final judgment and file names relative to the results directory. The [independent template](../windows/COVERAGE.csv) is separate and starts with 361 NOT RUN.

| Assignment group | Assigned | Initial pass | Initial fail | Initial blocked | Final pass | Final fail | Final blocked |
|---|---:|---:|---:|---:|---:|---:|---:|
| B2 Classic | 116 | 88 | 7 | 21 | 108 | 0 | 8 |
| B3 Lite | 117 | 93 | 7 | 17 | 109 | 0 | 8 |
| B4 Pro | 128 | 103 | 8 | 17 | 120 | 0 | 8 |
| All | 361 | 284 | 22 | 55 | 337 | 0 | 24 |

Zero NOT RUN and zero N/A in both developer tallies. All 301 original rows are represented, plus 36 new rows for the original findings and 24 for new defects. The 337 final passes are **277 original and 60 additional**. An assignment is a bundle of checks. Counts of assertions, repeated rows, launches, events and reference comparisons overlap and must not be added together.

These first counts describe the first recorded packaged developer observations including interrupted supplementary checks. They exclude prior R1 failures, build-stage pilots and a browser startup that executed no app checks. A shared driver failure can affect more than one assignment. Two concurrent Firefox Split checks per form affected 12 assignments across two case IDs. The affected assertions also included six QR inputs, one private Restore check and three premature Chromium Watch only checks. Repeat controls checked input delivery and worker completion. Interrupted range, route, session and form probes are separately indexed. The 24 environmental blocks were retained even where the browser portion passed. Initial attempts and final repeats remain available.

The two browser slots generally use Chromium 153 and Firefox 155. WebKit 26.6 supplies the second navigation, layout, QR focus and roll-review lane. Some rows share evidence such as the single independent wall-clock series, Chrome tab control, historical Chromium suites, static analysis and advanced Firefox Split checks. Linux controls are sampled functional comparisons. They provide no native Brave, Edge or Windows verdict.

### Preserved R1 corrections

All 54 PC assignments are represented. Each engine passed the following 672 focused checks on the packaged pages, including two shared teardown controls. The first parallel Firefox Restore check and interrupted shift run are preserved in [initial Firefox results](../evidence/results/initial-firefox). Serial controls checked the same distributed HTML.

| ID | Final developer outcome per engine |
|---|---|
| PC-01 | PASS. Failed imports preserved both records and the resolution guard. Joint 382 assertions with PC-04. |
| PC-02 | PASS. Six replay and shortcut checks. |
| PC-03 | PASS. Six matching count checks. |
| PC-04 | PASS. UTF-8, signature and input limits in the shared 382 checks. |
| PC-05 | PASS. 150 concealment, QR and draft checks. |
| PC-06 | PASS. 12 short-record warning and boundary checks. |
| PC-07 | PASS. 114 signed input and accessibility checks. |

### Packaged regression detail

| Tested area | Recorded final result |
|---|---|
| Creation and QR | Chromium and Firefox each passed 1,958 generation and 684 QR assertions. Each observed 139 generated checksums, 79 deterministic matches, 76 independent address checks and 76 replays. Each covered 54 primary and 12 Legacy decodes, 54 reimports and 48 image controls. |
| Restore and Explore | 4,456 assertions and 3,502 complete path and address matches including repeated observations. Pair checks above are a subset. Extended tests passed 3,452 assertions with 2,398 comparisons and limits passed 156 with 720 comparisons. |
| Core public vectors | 268 Workbench recovery assertions with 194 matching reference rows. Both engines passed 102 Watch only checks with 363 matching rows each and 90 Split checks with 12 recoveries each. |
| Word list and shift | Both engines passed 426 checks each covering 2,048 positions and numbering modes. Another 87 supplementary checks per engine exercised public forms, exports, consent and signed ruler behavior. Chromium checked notation, state retention and reentry. |
| Pro and file behavior | 239 focused dice checks, 37 conversion examples, 30 replacement cases across six forms plus unpaired and invalid states. Additional generated, imported and replayed cases are tracked separately. |
| Historical compatibility | Six Chromium suites passed 74, 48, 24, 30, 88 and 1 checks respectively, 265 total. Restricted Wallet Lab runtime excluded. |
| Page behavior | All 19 pages launched in three engines with two theme probes per page. Both guide types passed at 320 and 1,280 CSS px and A4 and Letter emulation in Chromium and Firefox. Chromium and WebKit completed 72 local navigation trips with 12 matching downloads across collection and standalone entry points. |

Reference checks used separate libraries for English words, checksums, public Bitcoin and Ethereum reference outputs, mnemonic sharing and QR decoding. The public examples include supported lengths, normalized passphrases, accepted paths, different dice conversion rules and edge cases. Compatibility with specific firmware, product security and randomness quality cannot be inferred from these samples.

### Accessibility, session lifetime and offline privacy

Chromium and WebKit passed 950 theme and width combinations, 152 effective zoom layouts, 190 keyboard sequences with 2,670 observed stops and 252 dynamic states including 96 modal states. The dialog series included 756 width measurements and 336 keyboard stops. The Chromium accessibility tree yielded 1,960 sampled named roles. The sampled text contrast minimum was 5.89 to 1 and the sampled edge minimum was 3.44 to 1. Nine WebKit Watch only center checks missed during scrolling and were clear after 500 ms without intervention. Recheck transient movement, high contrast, screen-reader announcements, actual zoom and display scaling on Windows. This is partial evidence for accessibility.

The [wall-clock series](../evidence/results/idle.json) used Chromium with both forms in every edition. Six Extend and six Resume sessions passed after resets roughly 25 seconds into the run. Each was active at 594 seconds, covered at 606 and 894, and expired at 906 and 915. That brackets the thresholds without claiming exact millisecond precision. Accelerated callbacks are separate. The [actual tab control](../evidence/results/visibility-real.json) observed 18 hidden and inert surfaces and 18 remasked returns across Legacy, Split and digital dice. Tab return restores the UI automatically. Manual Hide requires Resume.

Network monitors observed 81 final offline states per browser in Chromium, Firefox and an additional Chrome for Testing run. All 243 reported offline and no application external attempts, external successes, blocked external requests, sockets, unexpected permission prompts, page exceptions or recorded test markers in console output. No sampled application storage, cookies, IndexedDB entries or caches were populated. Firefox saw no service worker registrations. The two Chromium configurations could not query registrations on local pages and returned InvalidStateError and SecurityError respectively. Separate privacy runs sampled 43 states across 19 pages in each of Chromium and Firefox. Clipboard writes were mocked. The initial monitor changed six reload states and was corrected. WebKit route interception interfered with local Blob workers. A guarded comparison using a discard proxy and passive monitoring on both R1 and R2 resolved that driver artifact. See [the evidence](../evidence/results/access/worker-matrix.json).

The Linux host remained connected. Browser-generated traffic and machine-wide activity were unobserved. No network or OS security settings were changed. The monitor cannot assert that the host was physically offline, that the OS erased memory or that third-party software did not retain data. The [code review](../evidence/REVIEW.md) distinguishes application behavior from platform risks.

### Integrity and residual obligations

All four downloads were re-fetched by application commit and matched the [SHA-256 manifest](SHA256SUMS.txt). Fresh paths containing spaces, accented letters and non-ASCII characters passed. Each of the three 83-entry standalone manifests matched its own application files, and the 257-entry combined manifest included the exact three standalone ZIPs. All 252 launcher file hashes matched. CSP matched 48 inline blocks. All 23 executable worker occurrences were unchanged from R1. The original source tree and dependency lock were unavailable. All 225 bundled notice files were preserved. There is no new application dependency. Reproducibility starts at the exact packaged R1 input.

| Pending Windows verification | R1 evidence IDs in B2, B3, B4 order, Brave then Edge |
|---|---|
| WIN-02 · Live Narrator, complete keyboard and visual checks | E009, E010, E105, E106, E202, E203 |
| NET-01 · Verified host isolation and separate browser and machine traffic accounting | E013, E014, E109, E110, E206, E207 |
| WIN-01 · Windows local path, reload, Back and Forward, file policy | E007, E008, E103, E104, E200, E201 |
| WIN-03 · Actual browser zoom and separate Windows scaling | E011, E012, E107, E108, E204, E205 |

These 24 developer blocks include the 12 inherited R1 gaps. The other 12 were not R1 failures. Native Windows auditors must independently run **all 361 assignments** using the exact ZIPs, including real elapsed idle tests. Use [the single handoff](../READY-FOR-RETEST.txt). Preserve earlier evidence and report all fresh failures even when a repeat passes. No developer claim here constitutes independent approval. Remain offline with disposable public examples. No real funds, wallet credentials, device connection, private-key inspection, signing, transaction preparation or broadcast.
