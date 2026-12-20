# Keyboard and disclosure tests for R2-AX-01 and EX-RESUME-INPUT

These are offline developer checks for B2 Classic, B3 Lite and B4 Pro. They cover Expert, Workbench and Watch only. Native Windows retesting, installed Brave and Edge, and actual Narrator speech remain independent obligations. All counts here describe probes. They do not add passes to a Windows assignment inventory.

## Defect and remedy

On R2, masking retires the QR dialog and protected displays and makes the main region inert and hidden. Resume checks the deadline and closes the cover while the region is still unavailable. The browser cannot reliably return to a removed QR control or a masked editor. A header opener survives this sequence. The app had no explicit recovery step after it restored the main region.

R3 records only the identifier of an active non-dialog button. It focuses Resume when the hidden-session dialog opens. On a successful Resume, the main screen is available and its timer restarted before focus moves. The app tries the live button with the remembered identifier, a relevant draft or review button, then a header action. It rejects unavailable buttons, avoids field values and does not click the destination. There is no delayed refocus to overtake a later keystroke or route. Direct QR cancellation, Close and Escape still use their own dismissal path.

| Interactive HTML | R2 concealment and Resume line | R3 helper and handlers |
| --- | ---: | ---: |
| B2 Expert and Workbench, B4 Workbench | 3978 | 3977–4004 |
| B3 Expert and Workbench | 3694 | 3693–3720 |
| B4 Expert | 4130 | 4129–4156 |
| Watch only in all editions | 1333 | 1332–1359 |

## Before and after

The R2 baseline used the unpacked collection at `839330e935d093db5f196897c529baff2c8e2969`. The Windows evidence is under `R2/windows/results/20261220T032313Z` at `627ff956a4af7cb658324a940c06071340eceae5`, especially W350–W361 and EX-RESUME-INPUT.

Probe Legacy QR → Hide → Resume on the six full forms. Separately focus the Restore editor or Watch-only public input and press Escape, then Resume. Repeat with header Hide as a control. The expected result is a visible, usable, named action. In each completed baseline engine run, 6/6 QR and 9/9 ordinary returns had focus on the document body at both 500 and 1,250 ms. All 9 header returns worked in each engine. Some immediate observations were transient. The table shows body losses per engine at each sample, including the nine header controls.

| Linux headless engine | R2 immediate | R2 500 ms | R2 1,250 ms | Isolated correction at all three samples |
| --- | ---: | ---: | ---: | ---: |
| Chromium | 13/24 | 15/24 | 15/24 | 0 losses |
| WebKit | 9/24 | 15/24 | 15/24 | 0 losses |
| Firefox | 15/24 | 15/24 | 15/24 | 0 losses |

The isolated check applied just the focus change and refreshed affected script hashes on separate R2 pages. All 72 returns across the three engines reached a usable named button at the last sample. The integrated Chromium pilot recorded 1,845/1,845 passing checks on all nine pages. Pilots use shortened waits or a subset of pages. Each row contains its own source hash. Use only the final reports for packaged results.

## Final candidate and method

The final run uses newly extracted combined application pages from `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`. Each row identifies its edition, surface and exact HTML SHA-256. The focus probes do not independently repeat the entire matrix on standalone ZIPs.

- Each Expert and Workbench exercises Legacy restore and disguise, generated disposable backup, ordinary Restore, an individual Split share and a reconstructed backup. For each, check the opener, warning focus, consent gate, warning cancellation, deliberate reveal focus, Close, Escape and Hide followed by Resume. Reopen after each dismissal.
- On all nine pages exercise empty and populated inputs, repeated concealment, direct header Hide, removal, disabling and replacement of the opener, removal of the background content, rapid Escape after public derivation submission, and idle concealment. Also test an empty editor after changing practice mode on Expert and Workbench. Forced DOM conditions last only until reload. The derivation test checks responsiveness to immediate Escape and does not assume a worker was still pending on a fast host.
- Use keyboard activation, Escape, Tab and Shift+Tab. Playwright positions focus and prepares forms. The report records any programmatic fallback for reaching QR consent or Hide. The session dialog must take focus on Resume. Inspect the active element immediately after dialog disappearance and at target offsets of 500 and 1,250 ms. Record actual offsets, which may exceed targets under load. Browser time advances by 602,000 ms only for the synthetic idle trigger. Post-Resume delays use the host clock. See the broader session tests for real idle windows.
- Require a usable, named, on-screen button outside the dialog. Check the accessibility snapshot and center-point hit test after settling. Traverse in both directions and record the neighboring controls and inverse-key returns. Initial page-load body focus is separate from a lost Resume destination.
- Check that QR canvases, revealed phrases, displayed shares and Legacy output are absent, and that any populated protected editor is concealed and its value absent from the accessibility snapshot. The Watch-only public field may retain public data. Accessibility snapshots are compared in memory. Results store booleans, fixed control categories, durations and counts. No speech or OS-wide privacy assurance follows from these probes.

## Packaged results

The combined package completed on the first attempt with 7,524/7,524 checks on 27 browser and page combinations. Every edition passed 2,508 checks across its three forms and three engines. All 396 Resumes reached safe buttons at all 1,188 observations. All 396 forward and reverse Tab round trips returned to their original control. No QR consent or Hide required a programmatic Tab fallback. There were 432 warning openings, 324 deliberate reveals and 324 direct dismissals. Every check passed in these groups. No page errors, external request or web socket attempts were observed in the recorded probes.

| Headless engine | Checks | Resume cases | Cases with a late sample |
| --- | ---: | ---: | ---: |
| Chromium 153.0.8010.12 | 2,508/2,508 | 132 | 14 |
| WebKit 26.6 | 2,508/2,508 | 132 | 22 |
| Firefox 155.0 | 2,508/2,508 | 132 | 27 |

At least one sample in 63 cases arrived over 200 ms beyond its target on the busy host. The latest final sample arrived after 6,512 ms. A delayed sample alone cannot establish earlier focus. The 200 ms threshold selects additional observations and does not relax an assertion. All observed times remain in the reports.

The standalone schedule includes all 63 delayed cases, ordinary and header controls on every page, Legacy QR on all applicable pages, and 36 additional returns from word completion and invalid-word edit buttons. In the latter tests the draft contains only an incomplete or invalid token. The harness focuses the pending choice or Edit button, presses Escape, resumes and requires focus on the deliberate draft review button while the word controls stay concealed. The schedule also repeats paired setup and interruption cases together. Standalone checks use matching unpacked HTML hashes and retain the same post-Resume assertions. All 2,415/2,415 standalone checks passed across 163 cases. Chromium ran 49 cases, WebKit 54 and Firefox 60. All 63 previously delayed cases had all three samples within 200 ms of their targets. Three additional controls had one delayed standalone sample each. These were B3 Workbench Edit in Chromium, B3 Expert Edit in Firefox and B4 Expert header Hide in Firefox. All 49/49 additional checks on these cases passed with recorded sample offsets of 5–11 ms, 508–583 ms and 1,259–1,263 ms. All first attempts and repeats remain separate.

| Edition | Combined checks passed | Standalone checks passed | Extra timing checks passed |
| --- | ---: | ---: | ---: |
| B2 Classic | 2,508/2,508 | 732/732 | No late standalone sample |
| B3 Lite | 2,508/2,508 | 970/970 | 34/34 |
| B4 Pro | 2,508/2,508 | 713/713 | 15/15 |

These counts exclude initial setup interruptions and pilots. The timing checks include repeated scenarios and should not be added to a count of unique Windows assignments.

## Earlier attempts and repeats

- `R2-chromium.json` and `R2-webkit.json` contain launch errors before any rows. The environment helper was resolved incorrectly. Attempts to reuse occupied output names stopped at the guard before browser work. After fixing the helper path and choosing fresh names, both `R2-env-*.json` runs completed.
- `R2-firefox.json` stopped with three incomplete rows in the sandbox. `R2-direct-firefox.json` used parallel contexts and recorded six timing interruptions in nine rows. The serial repeat `R2-serial-firefox.json` completed on all nine. Keep the earlier interrupted observations separate. Use serial Firefox for the isolated and packaged tests.
- `demo.json` from `resume-initial.cjs` stopped after 90 checks. Restore lacked the expected demo population after the Create flow. The next script, `resume-first.cjs`, explicitly entered public examples. Both `target-pilot*.json` runs stopped at Combine after 150 checks each. `pilot.cjs` isolated the missing reconstruction profile in `pilot-combine.json`. The validation fault kept the expected follow-on control absent. `resume.cjs` sets the recorded two-share profile and completes `target-all.json`.
- `refined.cjs` adds accessible-action, geometry, mode and interruption checks. `wk-watch.json` and `fx-pilot.json` are targeted WebKit and Firefox pilots. The full runs use the same script at normal pace. No incomplete pilot counts toward the final matrix.

## Reproduction

Review the scripts before use. Run in a disposable offline environment with preinstalled Node 24.22.3, Playwright 1.63.0 with its three browser engines, and Python 3.12.14 with assertions enabled. Use empty browser profiles, no extensions, no credentials and a nonfunctional proxy for HTTP and HTTPS. The focused harness blocks clipboard access and external routes. For the full WebKit run, route interception would disrupt file workers, so the harness configures a dead loopback proxy, observes requests and rejects web sockets. No network isolation claim is based on browser settings alone.

Set `STANDALONE` to the parent of separately extracted `B2`, `B3` and `B4` directories. The shell example assumes the current directory contains the test scripts. Set `R2_ROOT` and `R3_ROOT` to the verified collection roots containing the three edition directories, `PATCH` to the reviewed focus patch in the R3 build evidence, and `OUT` to a fresh private scratch directory outside both collections. Do not run against a live profile. No audit results are written by this example into a distribution.

```sh
python -B isolate.py "$R2_ROOT" "$PATCH" "$OUT/isolated"
for engine in chromium webkit
do
  node probe.cjs "$R2_ROOT" "$engine" "$OUT/R2-env-$engine.json"
  node probe.cjs "$OUT/isolated" "$engine" "$OUT/iso-$engine.json"
done
node serial.cjs "$R2_ROOT" firefox "$OUT/R2-serial-firefox.json"
node serial.cjs "$OUT/isolated" firefox "$OUT/iso-serial-firefox.json"
for engine in chromium webkit firefox
do
  node refined.cjs "$R3_ROOT" "$engine" "$OUT/final-$engine.json"
done
python -B aggregate.py "$R2_ROOT" "$R3_ROOT" "$OUT" > "$OUT/summary.json"
python -B select_cases.py "$OUT" > "$OUT/selection.json"
for engine in chromium webkit firefox
do
  node timing.cjs "$STANDALONE" "$engine" "$OUT/standalone-$engine.json" "$OUT/selection.json"
done
python -B timing_summary.py "$OUT" "$STANDALONE" > "$OUT/timing-summary.json"
```

A targeted check can append a page such as `B3:expert` to the browser command for `refined.cjs`. Append `pilot` after the page only for a short diagnostic. The standalone selection tracks local timing observations. To repeat the published selection verbatim, use the recorded selection file in place of the generated selection. Select fresh output names. Review every false check and interruption even if a process exits normally. Preserve any repeats separately. In the summary, R2 and isolated arrays hold [case count, immediate body count, 500 ms body count, 1,250 ms body count, usable named buttons at 1,250 ms]. Packaged timing ranges show minimum and maximum observed offsets for the three samples.

### Optional elapsed-time follow-up

When a standalone sample also runs late, `extra.py` selects those cases for one additional independent observation in a fresh browser context. Keep all earlier evidence. The published plan required Chromium and Firefox. Adjust the loop to include exactly those engines whose local plan contains a nonempty list. The summaries compare elapsed offsets. A late harness observation and a missing focus destination have separate meanings.

```sh
python -B extra.py "$OUT" "$STANDALONE" > "$OUT/extra-selection.json"
for engine in chromium firefox
do
  node timing.cjs "$STANDALONE" "$engine" "$OUT/extra-$engine.json" "$OUT/extra-selection.json"
done
python -B extra.py "$OUT" "$STANDALONE" summary > "$OUT/extra-summary.json"
```
