# Digital dice disclosure tests

Developer evidence for R2-DIGITAL-MASK and EX-DIGITAL-MANUAL, the related SRC-03 checks (W003, W099, W196) and W338–W349. Additional EX-DETACHED-TEXT observations appear below. These are Linux developer checks. Windows assignments retain their own denominators and require independent execution.

## Reproduce

Use a dedicated, disconnected test environment with Node.js, Playwright and its browsers already installed. This series used Chromium 153.0.8010.12, Firefox 155.0 and WebKit 26.6. Use Chrome for Testing 153.0.8010.12 for the browser-window controls. Review the drivers and verify the input manifests first. Supply absolute paths. `APP` contains B2, B3 and B4 from the combined extraction. `SINGLE` contains their three standalone extractions side by side. `OLD` contains the verified R2 combined tree. Use a unique, empty output directory for each run. All browser inputs are disposable, copy is mocked and no raw records or accessible text are written to the evidence.

```sh
for engine in chromium webkit firefox
do
  node matrix.cjs "$APP" "$engine" packaged "$OUT/matrix-$engine.json"
  node wall.cjs "$APP" "$engine" packaged "$OUT/wall-$engine-combined.json"
  node wall.cjs "$SINGLE" "$engine" packaged "$OUT/wall-$engine-standalone.json"
  node flex-repeat.cjs "$SINGLE" "$engine" packaged "$OUT/flex-$engine.json"
  node tabs.cjs "$APP" "$engine" packaged "$OUT/tabs-$engine.json"
done
node native-tabs.cjs "$CHROME" "$APP" "$OUT/chrome-visibility.json"
node detached.cjs "$OLD" "$OUT/retired-r2.json"
node detached.cjs "$APP" "$OUT/retired-combined.json"
node detached.cjs "$SINGLE" "$OUT/retired-standalone.json"
```

For the R2 reproduction, run `matrix.cjs` and `wall.cjs` with `"$OLD"` and phase `baseline`. The expected reproduction produces a nonzero exit. Review each observation even when exit status is zero. Tabs can be BLOCKED, and detached-node probes are descriptive. For focused debugging append an edition and form such as `B3/workbench` after the JSON path. The full timer series uses six isolated contexts, one per form, with time measured in each page. On slow systems run each pair separately and keep every attempt.

These checks open local files. Route handlers abort unexpected requests and WebSockets. Playwright contexts also use offline mode except on WebKit, which uses routing. The separate direct Chrome driver uses a disposable browser profile, a local debugging pipe, browser network emulation and event counters. This is application-level observation only. No physical network isolation, native clipboard behavior, OS-level screen reader or live wallet is certified. The browser drivers cannot revoke a copy already submitted to an operating system.

## What the records mean

R2 application commit `839330e935d093db5f196897c529baff2c8e2969`. Packaged R3 application commit `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`. The raw JSON reports use edition, form, booleans, timings, counters and file hashes. Compare the recorded HTML hashes to the package manifest. The transient examples never need to be recovered.

### Real elapsed time

Every row first attempts manual copy and explicit Mask. The separate delayed case uses a fresh Show, the 12-word setting and a 55-roll digital record. The mocked clipboard is denied ten seconds later. A MutationObserver records when the primary display and fallback disappear. Each checkpoint compares visible and accessible disclosure, the old textarea, its selection and the controls. The final Show confirms the original legitimate batch remains available after expiry.

- `pilot-baseline-wall-*` used `wall-first.cjs`. All 18 trials detected surviving secondary disclosure. An observer also tried to inspect a removed element during final cleanup, one harness exception per trial. Retained for diagnosis.
- `baseline-wall-*` repeated with `wall-repeat.cjs` disconnecting the observer before cleanup. No exceptions. Mask left a readable, accessible manual field in 18/18 cases. In 18/18 delayed runs the primary was masked after 30.001–30.054 seconds but the fallback was still readable and accessible at 31 and 39 seconds. It disappeared after 40.005–40.234 seconds.
- `targeted-wall-*` used the isolated digital fix and the same corrected observer. All 18 trials passed. Intermediate tests do not substitute for the final package runs.
- `packaged-wall-*-combined` and `packaged-wall-*-standalone` used `wall.cjs`, which also records the input digest and allows longer test-driver startup. All 36 trials passed all 612 assertions. No observed external requests or page exceptions. Every delayed trial retired both disclosures on the same observer delivery, 30.001–30.618 seconds from the start. The denial arrived at 10.002–10.562 seconds. No secondary disclosure outlived the primary.

| Target seconds | Actual sample range in seconds | Primary still open | Readable fallback | Accessible record |
| --- | --- | ---: | ---: | ---: |
| 29 | 29.005–29.410 | 36 | 36 | 36 |
| 30 | 30.003–31.690 | 2 | 2 | 0 |
| 31 | 31.006–32.609 | 0 | 0 | 0 |
| 39 | 39.004–39.697 | 0 | 0 | 0 |
| 42 | 42.008–44.194 | 0 | 0 | 0 |

The 30-second sample is observational. Two DOM reads preceded dispatch of the queued timer. The sequential accessibility reads followed it. See per-row timestamps for scheduling uncertainty. The browser can delay execution under load or suspension. A 30-second deadline cannot guarantee a precisely timed screen update. Explicit Mask retired the secondary element and cleared its selection in every final trial. Its `ms` field is measured from page start, separate from the delayed test.

### Controlled lifecycle and accessibility

- A–D exercise immediate rejection, late rejection after Mask or timeout, and existing fallback at the primary deadline. E–J cover cancellation, Hide/Resume, Clear, navigation, length/source change and restart. K–N reverse the completion order, settle stale requests, dispatch an obsolete timer, test fresh disclosure and attempt copy while covered. O exercises append under cover and deliberate re-reveal. P–Q have separate browser-transition records below. R–U model unavailable clipboard, synchronous throw, rejected promise and success. V exercises Undo, browser history and reload after Clear. W uses keyboard activation, focus, selection and cancellation. X inspects the accessible page structure during the retirement assertions. Y–Z include single draw, batch and each supported word-count/method pairing. Additional checks include blur, print handling, overdue callbacks before timer dispatch and append during an open first disclosure.
- `baseline-matrix-*`, `matrix-p1` and `targeted-matrix-*` preserve early `matrix-first.cjs` runs. Firing all queued deadlines together obscured the independent fallback deadline. `matrix.cjs` fires the primary callback alone and adds overdue-action checks. On R2, `r2-matrix-*` shows failures A, B, C, D, B success, L and M on all 18 form/engine pairs. M tests a captured stale callback directly and does not establish that a browser will execute a canceled timer. The small `rc2-matrix-pilot` ran before final packaging. `target-only.py` records the intermediate digital-only transform for historical diagnosis and must not be used to rebuild the final package.
- `packaged-matrix-*` passed 1,509/1,509 assertions, including 870 accessible structure inspections. The 111 configuration visits cover five fixed forms at five lengths and B4 Expert at twelve supported combinations per engine. The B4 Expert matrix changes method with a pending copy during initial disclosure. Before a first Mask, the primary may stay visible with the same deadline while the secondary is retired.
- `packaged-flex-{engine}` exercised each of the twelve choices on standalone B4 Expert, with both expiry and a deliberate Mask **before** the method change. The first test incorrectly reused the initial-draw expectation. Its 36 method-change assertions failed, 288 other assertions passed. Inspection of the guarded refresh branch found a second concealment on method change after a previous Mask. `flex-repeat.cjs` requires that stronger behavior and requires proof the same record remains available on a deliberate Show. `packaged-flex-repeat-*` passed all 360/360 assertions and included 144 accessible structure inspections on the same HTML. No application change occurred between runs.

### P and Q observations

`tabs-pilot` observed no trusted visibility transition for four checks in Playwright-controlled Chromium. `packaged-tabs-firefox` and `packaged-tabs-webkit` similarly lacked trusted page visibility events in all 12 tab checks per engine, so those attempts remain BLOCKED. Synthetic blur concealed the data in all these controls. A synthetic event cannot establish actual tab behavior. Native window minimization was unavailable in those two headless drivers.

The first direct Chrome attempt closed its pipe before any test in the default container sandbox. Firefox also stalled at startup under that confinement. A permitted run outside the extra filesystem sandbox succeeded. `nativepilot` exercised B2 Expert, followed by `packaged-chrome-visibility` on all six forms. With a direct, headless Chrome for Testing session we observed trusted hidden and visible events for 12 tab transitions and 12 browser-window minimize/restore cases. Each form was tested with a selected manual field and a pending promise. The main area was hidden and inert while away and the secondary value remained absent after return and denial. All 24 controls passed, including Chrome accessible-tree checks. Repeat on a native Windows desktop with actual Brave and Edge windows.

### EX-DETACHED-TEXT

Additional diagnostic observation, outside the Windows assignment totals. `stale.cjs` first retained deliberate test references to the primary history and last-face elements while a synthetic out-of-range record triggered the **Batch rejected** screen. `detached-pilot` used B2 Expert, `detached-baseline` used all R2 forms and `detached-final` used the combined R3 extraction. In both versions, the five fixed forms detached those two elements with text still set. B4 Expert cleared both. This happens when an invalid batch is rejected, separate from Mask and expiry.

In the fixed generator the rejection branch clears its active record before rebuilding the screen. The teardown drops listeners and the old view, but the primary wipe in `coverBatch` skips an already empty record. A held JavaScript reference can therefore retain old text even though the form has gone. The active page has no route to display this rejected batch again. Browser-managed promises can temporarily retain callbacks. Clearing the in-page UI cannot withdraw data previously passed to a clipboard implementation.

`detached.cjs` ran a small standalone pilot followed by a Chromium weak-reference series. Each of R2, R3 combined and R3 standalone had twelve checks across six forms using pending denial and existing manual-selection paths. Each set reproduced old primary text in 10/12 instrumented observations. Each set had zero connected old fields, visible old nodes, stale selections, exposed accessible values or reappearances after settlement or restart. All six existing manual fields per set were detached, blank and unselected. The diagnostic takes no heap snapshot. It uses only boolean `WeakRef` liveness observations after collection requests. The arrays represent the history, the last face and, where applicable, the manual field.

The first collection while denial remained pending still found live references in all six pending cases per set. The instrumented pending promise is intentionally held until denial. On the manual path some weak references also survived the first collection. After settlement and a further collection request, none of the 36 cases retained these nodes. None were detected after restart or Clear either. This does not demonstrate general memory erasure, nor does the test alone attribute liveness to a particular retaining path.

Recommendation for further hardening is to clear primary node text during rejected-batch teardown even when the source string was already cleared. No functional or visible disclosure was confirmed here. Treat general browser memory retention as a limitation and keep this case in independent checks.
