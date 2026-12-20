# Findings and verification • R2 to R3

This register covers all three editions of **Flexible Dice**. The [independent R2 report](../R2/windows/results/20261220T032313Z/REPORT.md), [individual observations](../R2/windows/results/20261220T032313Z/EVIDENCE.md) and [original assignment records](../R2/windows/results/20261220T032313Z/COVERAGE.csv) are preserved at `627ff956a4af7cb658324a940c06071340eceae5`. We use the W numbers from that record. The same 361 identities start the [R3 inventory](windows/COVERAGE.csv). The 42 new identities are at its end. The separate [developer record](evidence/results/DEVELOPER-COVERAGE.csv) and [evidence map](evidence/results/EVIDENCE-INDEX.csv) concern Linux tests only. Independent R3 Windows results are pending.

R2 first had 291 PASS, 15 FAIL and 55 BLOCKED. Of 158 rows with repeats, the native preview repeats resolved 24 blocks, a tab recorder correction resolved one and 12 digital controls exposed the privacy issue. The final 316 PASS, 27 FAIL and 18 BLOCKED concern 361 assignments. The 27 failed assignments come from **two distinct findings**. No comparative evidence establishes which release introduced them.

## EX-DIGITAL-MANUAL • Medium • Corrected in R3

**Where and why.** B2, B3 and B4 Expert and Workbench. Installed Brave and Edge on Windows. W003, W099 and W196 (SRC-03) plus W338–W349 (R2-DIGITAL-MASK). R2 covered the history and face, but the copy feedback used a separate revision and timeout. A pending confirmation could still render a manual field or the existing selection could remain readable. The original tests of Hide, Clear and the primary display did not rule this out.

**Reproduce.** With a disposable 12-word digital example, collect 55 test rolls. Use Hide and Resume, then Show. Confirm copy against a local denial mock. Mask the history. Separately reject the pending mock after mask or timeout. Also deny at ten seconds and inspect the display, selection and accessibility tree at 31, 39 and 42 seconds. Do not write to the system clipboard. On R2 the independent auditor found 24/24 immediate exposures and 12/12 in each of three delayed scenarios. The 36 full Hide, Clear and cancel controls succeeded. This was local display exposure. No network disclosure or wallet calculation error was demonstrated.

**Correction.** [Shared roll edits](evidence/build/digital/patch.py) give the history, last face, confirmation, selection and fallback one deadline. Mask invalidates both timer and copy owners, resets the selected field and clears the visible text. Completion requires the same live confirmation, revision, permitted session, remaining review time and unchanged digits. Appending does not restart the active window. A fresh deliberate Show can recover the retained draft. A completed clipboard write cannot be undone.

**Developer evidence.** All 18 R2 elapsed controls exposed the manual copy at both 31 and 39 seconds. Across 36 R3 elapsed trials on both package paths, both displays retired in the same mutation delivery. At 31, 39 and 42 seconds no fallback was displayed, selected or exposed to the accessibility probe. The observed shared closure ranged from 30.001 to 30.618 seconds. Two samples still showed both displays near the deadline before the browser dispatched its timer. The packaged matrix recorded 1,509 passing assertions across 18 form and engine pairs. See [digital tests](evidence/tests/digital/) and [results](evidence/results/digital/). Exact wall time is subject to browser scheduling. Masking cannot erase saved clipboard history, application process memory or material already read by another party.

**Independent retest.** Repeat all 15 original rows and W362–W373 including denied, unavailable, delayed and reversed clipboard operations, real tabs, minimization, 30-second timing, fresh disclosure, cancellation, stale timers, native speech and a retained batch. Test each package path. A merely hidden history cannot substantiate a pass.

## R2-AX-01 and EX-RESUME-INPUT • Low • Corrected in R3

**Where and why.** W350–W361 cover QR in all six Expert and Workbench forms. EX-RESUME-INPUT extends to all nine interactive pages including Watch only. On R2 dismissing the cover closed the modal before the background was available. A removed QR action or hidden field could no longer receive implicit return focus. The still-active header opener often could. The missing step was explicit focus recovery after resuming the session.

**Reproduce.** Use keyboard navigation with a public Legacy example. Open the QR warning, reveal, Tab to Hide now, Enter and then Enter on Resume. Separately Escape from an ordinary Restore input or Watch-only field and resume. Inspect the named focus target immediately, at 500 ms, at 1.25 s and after forward and reverse Tab. Compare direct warning cancel, Close, QR Escape and header Hide. The R2 auditor recorded 72/72 QR returns and 18/18 ordinary returns to body. Direct QR dismissal succeeded 216/216 and the 18 header controls succeeded. The covered material stayed concealed. No speech result follows from a focus event.

**Correction.** The [focus edit](evidence/build/focus/patch.py) saves only the ID of a non-dialog button, focuses Resume when entering the cover and resolves an available, named button after unmask and timer renewal. It checks visibility, enabled state, inert ancestors and actual focus. A draft action or header is available when the old target is gone. Focusing never activates disclosure. No later callback competes with the user's next key. Direct QR dismissal is unchanged.

**Developer evidence.** In Chromium, WebKit and Firefox the R2 baseline lost focus on 15/24 returns per engine at both delayed samples, with nine successful header controls per engine. The isolated correction had zero losses in 72 returns. See [focus procedure](evidence/tests/focus/README.md) and [final evidence](evidence/results/focus/) for integrated trials, offsets, attempts and limits. Repeat W350–W361 and W374–W391 on both package paths in installed Brave and Edge. Include ordinary Escape and Watch only, detached and disabled targets, rapid navigation, direct dismissals, continued concealment and live speech.

## Additional developer findings

### EX-ENTRY-MANUAL • Medium • Corrected in R3

All six forms in the three editions, physical and hybrid, both entries. This is a developer extension of EX-ROLL-REVIEW and EX-DIGITAL-MANUAL. R2 did not have dedicated assignments for it. Review an entry using the disposable 55-face fixture. Request copy after ten seconds against a denied mock, or delay the denial itself. Inspect at 31 seconds. Both requesting and offering a manual copy could start another full window. In the R2 control, 24/24 combinations still showed the field. R3 reuses the original entry deadline and clears the temporary field, text and selection. It also invalidates stale work after edit, cancellation or dismissal. No roll parsing or generation rule changed.

The initial controlled comparison passed all 24 corrected cases. The final six-scenario matrix passed 144 cases per engine in Chromium, Firefox and WebKit. In the first Chromium wall-clock series 23/24 met the declared time tolerance. One B3 Workbench hybrid first review closed at 31.579 seconds. That observation remains a timing failure even though the fallback was gone by the next inspection. See [first attempts and repeats](evidence/results/secondary/ATTEMPTS.md). Do not infer a cause from host load alone. Repeat W392–W403, including physical and hybrid, both entries, masked drafts, late callbacks, scheduling under load and accessible selection. These 12 rows explain the increase from 391 to 403.

### EX-GUIDE-EDGE • Low • Corrected in R3

All three recovery cards and wallet records. Additional testing under WIN-02 and WIN-03 found a selector relying on currentColor when the guide's edge variable was unavailable. Test System under both color preferences at 320 and 360 CSS pixels, including focus. The R2 sample flagged 24/48. [Styles](evidence/build/visual/patch.py) now use the accent fallback for the absent border variable. The R3 sample passed 48/48. Recheck focus and control visibility with Windows colors, zoom and display scales. [Presentation evidence](evidence/results/visual/) records measured samples and exclusions.

### Other R2 observations

| ID and severity | R2 scope, reproduction and cause | R3 correction and evidence | Independent action and limit |
|---|---|---|---|
| EX-VERSION • Low | At 320 CSS pixels the three edition launchers explicitly hid the marker in CSS. The titles were correct. | A compact marker stays in the header. The style edit above and header hit tests cover all 19 pages. | Recheck at narrow widths, large zoom and long rendering fonts. Linux font metrics are insufficient. |
| EX-TRANSITION • Low | Change launcher theme, especially into dark, and inspect before and after settling. Color interpolation could leave foreground, border and background out of sync. The R2 report distinguished transient samples from settled contrast. | Removed the affected launcher and interactive control fades. Sampled immediate and settled frames in the presentation suite. | Repeat theme switches and intermediate frames. No blanket WCAG certification. |
| EX-PACKAGING • Informational | The R2 Windows rebuild had matching application payloads but the host's default creator flag changed ZIP bytes. | [build.py](evidence/build/build.py) explicitly specifies creator and all member metadata. Two clean builds and a third toolchain matched. | Follow [REBUILD.md](evidence/REBUILD.md) on Windows. Original pre-bundle sources and lock remain unavailable. |

## Distributed source locations

Line numbers refer to unpacked release HTML. Use the named helpers if the viewer wraps a generated line. The first two pairs identify coverBatch and the manual selection statement. The other pair identifies the old handler and new focus helper.

| Release surface | R2 roll lines | R3 roll lines | R2 session → R3 rememberResumeButton |
|---|---|---|---|
| B2 Expert and Workbench | 6334, 6479 | 6377, 6557 | 3978 → 3979 |
| B3 Expert and Workbench | 6170, 6315 | 6213, 6393 | 3694 → 3695 |
| B4 Expert | 7280, 7425 | 7323, 7503 | 4130 → 4131 |
| B4 Workbench | 6454, 6599 | 6497, 6677 | 3978 → 3979 |
| All Watch only | No roll form | No roll form | 1333 → 1334 |

## Windows obligations

Each assignment below was BLOCKED in the R2 final CSV and is still BLOCKED for this developer environment. R2's prose table listed the twelve inherited cases separately from the six scaling cases. The ledger includes both. Each independent R3 assignment starts NOT RUN. Complete the [native procedure](windows/NATIVE-WINDOWS.md) and record observations for both browsers separately.

| ID | Edition | Browser | Case | Developer status | Evidence still needed |
|---|---|---|---|---|---|
| W009 | B2 | Brave | WIN-02 | BLOCKED | Live Narrator and complete manual keyboard traversal |
| W010 | B2 | Edge | WIN-02 | BLOCKED | Live Narrator and complete manual keyboard traversal |
| W011 | B2 | Brave | WIN-03 | BLOCKED | Direct browser menu zoom plus independent Windows scaling |
| W012 | B2 | Edge | WIN-03 | BLOCKED | Direct browser menu zoom plus independent Windows scaling |
| W013 | B2 | Brave | NET-01 | BLOCKED | Physical disconnect plus DNS and failed connection tracing |
| W014 | B2 | Edge | NET-01 | BLOCKED | Physical disconnect plus DNS and failed connection tracing |
| W105 | B3 | Brave | WIN-02 | BLOCKED | Live Narrator and complete manual keyboard traversal |
| W106 | B3 | Edge | WIN-02 | BLOCKED | Live Narrator and complete manual keyboard traversal |
| W107 | B3 | Brave | WIN-03 | BLOCKED | Direct browser menu zoom plus independent Windows scaling |
| W108 | B3 | Edge | WIN-03 | BLOCKED | Direct browser menu zoom plus independent Windows scaling |
| W109 | B3 | Brave | NET-01 | BLOCKED | Physical disconnect plus DNS and failed connection tracing |
| W110 | B3 | Edge | NET-01 | BLOCKED | Physical disconnect plus DNS and failed connection tracing |
| W202 | B4 | Brave | WIN-02 | BLOCKED | Live Narrator and complete manual keyboard traversal |
| W203 | B4 | Edge | WIN-02 | BLOCKED | Live Narrator and complete manual keyboard traversal |
| W204 | B4 | Brave | WIN-03 | BLOCKED | Direct browser menu zoom plus independent Windows scaling |
| W205 | B4 | Edge | WIN-03 | BLOCKED | Direct browser menu zoom plus independent Windows scaling |
| W206 | B4 | Brave | NET-01 | BLOCKED | Physical disconnect plus DNS and failed connection tracing |
| W207 | B4 | Edge | NET-01 | BLOCKED | Physical disconnect plus DNS and failed connection tracing |

Use the [574 speech tasks](windows/NARRATOR.csv), [1,614 presentation cases](windows/PRESENTATION.csv) and [136 network observations](windows/NETWORK.csv). These subtests do not add assignments. Browser event samples and visual snapshots cannot certify speech. Layout sizes and simulated pixel density cannot certify OS scaling. Separate blank browser controls from application requests. Edge background traffic was also observed without the app in R2. A denied service-worker enumeration leaves registration status unknown.

The additional W007/008, W103/104 and W200/201 Windows path checks passed on R2. This Linux developer handoff leaves those six native R3 checks BLOCKED as well. Repeat both paths using clean extractions and actual Windows filesystem and browser policy. Native preview results from R2 do not carry over.

## Additional observations and limits

### EX-DETACHED-TEXT • Informational • Memory hardening follow-up

During digital rejection controls in Chromium, on five fixed forms (B2 and B3 Expert and Workbench and B4 Workbench), an instrumented test could still read the old primary face and history through references it deliberately retained to disconnected nodes. Trigger a synthetic rejected record with either a pending mock or a displayed manual selection. Compare the active DOM, selection and accessibility output, then the disconnected test references separately. R2, R3 combined and R3 standalone each retained primary text in 10/12 detached-reference probes. B4 Expert cleared those nodes. No connected, visible or accessible copy, selected fallback or supported route to restore that rejected record was found. See [the test notes](evidence/tests/digital/README.md) and [retained controls](evidence/results/digital/).

Rejection clears the active model before teardown on the fixed forms. The primary cover function then sees no batch and returns after cleaning copy UI. The old view has been replaced. Holding a pending promise can extend object lifetime. In these tests no observed weak reference remained live after settlement and further collection. That observation cannot guarantee erasure. I left rejection and garbage collection behavior unchanged. This was not evidence of a surviving usable disclosure. The Windows auditor should try to reproduce any active document, selection, history, accessibility or application route back to a discarded batch. Report that separately if found.

### EX-WATCH-VIEWPORT • Observation • Native inspection requested

Each Watch-only page had an initial textarea whose center fell below a 320 × 640 view during keyboard testing. The top and outline were visible and a point in each control remained reachable. This came from a narrow-view probe, with no confirmed missing input or fully obscured focus. No R2 Windows regression is established. [Presentation results](evidence/results/visual/VISUAL-RESULTS.md) retain the three measurements. No automatic scrolling was added here. Repeat at native menu zoom and Windows scaling with the caret at each end, scrolling, Narrator and Shift+Tab. Report inaccessible or obscured editing separately.

### R3 repeat evidence

The unchanged second EX-ENTRY-MANUAL elapsed series passed 24/24 within the same limits, with closures from 30.002 to 30.024 seconds including the former outlier at 30.006. A separate timer comparison did not establish the cause of the earlier delay. The keyboard suite recorded 7,524/7,524 checks on the packaged combined tree across all three engines. All 396 Resume cycles ended on safe buttons at all three sampled times. See the [focus reports](evidence/results/focus/) for observed delays and standalone resampling. No native speech inference follows.

The extra standalone B4 Expert digital method-change probe initially passed 288/324 assertions. It expected the post-mask state to behave like an initial draw. The guarded path intentionally covers again after a method change. The revised probe requires concealment and correct deliberate recovery of the same record. It passed 360/360 without changing the application. The first failure remains in [the digital evidence](evidence/results/digital/). Headless Firefox and WebKit could not produce a trusted tab transition. A synthetic blur cannot close that gap. The separate Chrome for Testing controls passed all 24 real tab and window transitions.
