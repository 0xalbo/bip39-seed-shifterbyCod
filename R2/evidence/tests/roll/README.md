# Dice disclosure regression notes

The inputs are public test fixtures. Each script uses a fresh Playwright context per edition, form and source. Chromium uses browser offline mode. For WebKit, which blocks local files with offline emulation, the harness permits only the exact local document, blocks nonlocal requests and intercepts sockets. These are Linux development observations. Browser controls do not establish machine isolation. No real clipboard, private keys, accounts, camera, transactions, devices or funds are involved. These tests never output a roll value or generated phrase.

Read the scripts before use. With Node and the pinned Playwright browsers preinstalled, run from a fresh output directory. Pass a verified extraction root and the fixtures directory from the audit handoff, then the phase and a fresh output filename. For a baseline run, supply the verified R1 extraction in place of R2 and set the phase to `baseline`. For a local patch test use `targeted`. The same R2 checks run against `packaged`.

    node roll.cjs "$APP_ROOT" "$FIXTURES" packaged roll-packaged.json
    node digital.cjs "$APP_ROOT" "$FIXTURES" packaged digital-packaged.json

## Counting

- EX-ROLL-REVIEW runs twice on each of 24 combinations of three editions, two forms, two sources and two browser engines. A trial verifies a visible second review during a controlled read, checks that the replacement was committed and the old control disabled, then checks the text, child nodes and disclosure state. The matrix counts are part of the assertion totals.
- The extended script also tests current first and second reviews, invalid and repeated imports, delayed and overlapping operations, manual edits, masked and pending states, copy cancellation and simulated denial, automatic expiration, method changes where offered, restart with a different source and length, keypad and paste, invalidation and Clear. The clock control affects only 30-second review callbacks and never substitutes for real session tests.
- R2-DIGITAL-MASK has 12 combinations. After Hide the last face and previous rolls must be absent and cannot return through additional draws. Explicit display must restore the same record. The tests check the review callback, a simulated pre-print event, a simulated blur, copy reset, generation or documented uniform rejection, Clear and a separate denied random source. Simulated events do not validate printing, native window focus or actual entropy quality.
- The baseline phase tests for the reported **defect**. A true value in `stale` or `visibleAfterResume` in R1 records a reproduction. Only the corrected phases require absence of that behavior. An incomplete row is a missing result, never a pass. No Windows, Brave or Edge observations are inferred from these results.

## Earlier attempts retained

| Evidence | What happened |
|---|---|
| baseline-1 | Chromium 153 reproduced all 24 local trials. System Chromium 156 refused local file access under browser policy, leaving the second lane blocked. No policy was changed. |
| baseline-2 | Repeated in Chromium and guarded WebKit. All 48 observations reproduced stale review. |
| digital-1 | The initial driver waited for a physical-only entry field on the digital screen. It timed out before any assertions. |
| digital-2 | After waiting for the batch control, both the last face and the displayed record returned on Resume in all 12 R1 combinations. |
| method-1 and method-2 | An R1 B4 Expert diagnostic initially expected a late read to overwrite a changed method. An unchanged replay showed the opposite. Both engines preserved the earlier pair, closed the review and blocked generation pending a deliberate choice. This is the correct outcome. |
| replacement-1 | Isolated R2 review matrix before adding the broader tests. No stale disclosure in 48 trials. |
| digital-targeted1 | Initial R2 tests reached 156 successful checks across all 12 digital combinations. Subsequent runs added the timeout callback, simulated print event and source denial. |
| roll-targeted1 | The extended driver initially waited for a pending read to commit despite a new **first** disclosure. That action refreshes confirmation state and interrupts the pending read. The corrected driver checks the retained pair and visible interruption, requires generation to stay blocked, then submits a new valid replacement and checks the review closes. A **second** review alone still allows the read to complete, as in the original 48 trials. |

The corrected scripts retain the application behavior and distinguish the two paths. Pilot filenames describe intermediate audit observations and do not imply independent approval.
