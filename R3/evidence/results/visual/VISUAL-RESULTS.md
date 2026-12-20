# R3 presentation observations

Developer regression on Linux, using the combined R3 archive from application commit `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`. The ZIP SHA-256 was `18d93031b8293e797d63eb1a5d79131f5a497c39881b7848160c5ec0f1d0e728`. The clean extraction had 258 members. The 19 HTML files matched the retrieved tree. The logs here cover the combined installation. They add no independent Windows verdicts or assignment IDs.

## R2 observations and targeted correction

The prior independent Windows evidence is in R2/windows/results/20261220T032313Z/EVIDENCE.md under EX-VERSION, Presentation sheet and Narrator sheet. The comparison used R2 application commit `839330e935d093db5f196897c529baff2c8e2969`.

- **EX-VERSION**. The first 320-pixel smoke test missed 3 markers in 8 pages. The four-launcher probe then missed 15 of 40 states, all three edition launchers at 320 across five themes. The pilot corrected all 15. The repeated final measurements include actual text fragment and header hit tests.
- **Theme changes**. The short R2 probe flagged 126 of 1,618 visible text measurements immediately and 106 two animation frames later. A longer control measured 97 immediately, then 100, 0, 0 and 0 at the requested delays of 100, 370, 1,000 and 2,250 ms. Timing and counts differed from the Windows sample. Actual delays varied with rendering and load. Both observed temporary loss of readable contrast and no visible flags at the last reading. The synchronous color correction removed the sampled transitions.
- **EX-GUIDE-EDGE**. The first CSS pilot and the early R3 matrix each flagged 12 low-contrast guide picker edges among 475 states. A dedicated R2 System probe confirmed 24 transparent edges in 48 states under light and dark preferences. With the accent fallback, the repeat had zero transparent borders in 48 states and the second 475-state pilot had no border flags. The existing label and arrow remained visible even in R2.

The archive retains the R2 base series, R2 style pilots, intermediate R3 target series, pre-packaging rc2 controls, and final series. One setup invocation selected the wrong shell environment and stopped before opening a page. The first workflow pilot completed 240 states. Twelve setup timeouts prevented 180 additional states because the driver omitted required form choices and attempted to click disabled controls. The corrected intermediate run measured all 420. Its hash set differs from the final R3 pages. A preliminary summary produced while data was still being written failed its own consistency check. The final verification uses only the completed snapshots, including records of incomplete runs.

## Final extracted archive

These are supplemental browser observations. Each matrix combination or keyboard sequence is one observation in its own series. Text samples, repeats, diagnostic controls and individual keyboard stops are not added to the totals.

| Series | Initial observations | Final observations | Findings |
|---|---:|---:|---|
| Chromium 153.0.8010.12 matrix | 475/475 | 475/475 | All pages, themes and widths |
| WebKit 26.6 matrix | 475/475 | 475/475 | All pages, themes and widths |
| Firefox 155.0 matrix | 0/475 | 475/475 | Initial runtime stalled before a measurement |
| Chromium marker geometry | 95/95 | 95/95 | 128 text fragments and 364 header controls in view and hit-tested, no pairwise control overlap |
| Chromium guide System picker | 48/48 | 48/48 | Both runs had zero transparent edges |
| Chromium theme timing | 40/40 | 40/40 | 1,633 text measurements per sampling point, zero flags at all five points |
| Chromium workflow states | 420/420 | 420/420 | 135 long public results, 135 invalid forms, 135 session covers, 15 expanded launcher states |
| Chromium keyboard sequences | 37/38 | 38/38 | One navigation timeout, three center point misses discussed below |
| Chromium forced colors | 76/76 | 76/76 | Forced-colors active on all 76 |
| Chromium simulated density | 152/152 | 152/152 | Returned ratios matched 125%, 150%, 175% and 200% requests |
| Chromium viewport projections | 76/76 | 76/76 | Four paired viewport and simulated ratio settings, zero overflow or out-of-bounds controls |

Across these series, 1,894 of 2,370 planned observations were captured on the first attempt. All 2,370 were captured after repeats. These are coverage counts. Native Windows obligations and the unsuccessful zoom diagnostics below remain separate.

The three matrices each measured 18,080 rendered text samples immediately and again after two frames. Each engine had zero sampled text, field edge, marker, control bounds or horizontal overflow flags. The minimum ratios in the matrices were 5.317 for normal text and 3.435 for large text. No complex-background, native-control or exhaustive accessibility conclusion follows. Coverage and visibility filters are described in VISUAL.md.

The first Firefox process reported the engine version but stalled before the first row and was stopped after more than six minutes. The second isolated browser run used the same script and data with an approved runner that supported Firefox. The retained IDs are final-firefox and trusted-firefox. Chromium focus first timed out loading B3 Workbench at 1280 under heavy load. The same six-second limit and script measured all 38 sequences in a fresh run. Both final-picker and final-picker-repeat measured 48 states. The run named final-picker-repeat actually finished first because the scheduled final-picker followed the stalled first Firefox process. Only one guide run contributes to the table.

Of 608 forward and reverse key presses, 108 crossed the page boundary on launchers and guides. All 500 in-page focus samples had a programmatic name under the probe heuristic, a visible focus indicator and a measured outline ratio of at least 3. Three first-entry Watch-only textarea centers were below the viewport at 320 × 640, one per edition. This also occurred in the pilot. The upper part and outline were visible, and all 500 controls were hit at one of the three sampled heights. Retain a manual narrow-screen check of the full field and reading order.

## Zoom and Windows limitations

Direct browser zoom remains **BLOCKED**. The first two temporary system Chromium 156.0.8078.79 profile attempts stopped on local navigation with a generic error. The diagnostic repeat reported ERR_BLOCKED_BY_ADMINISTRATOR. All three recorded zero rows. The restriction was left in place. In the separate Chromium headless-shell test engine, changing the requested preference from 100% to 150% did not change the 1280 × 960 viewport or device pixel ratio. Firefox automation sent shortcut requests but measured 1366 × 682 and ratio 1 at every step. None established an effective browser zoom change.

The separate viewport projection used 1280 × 960, 1024 × 768, 853 × 640 and 640 × 480 at simulated ratios of 1, 1.25, 1.5 and 2 respectively. All 772 sampled control boundaries fit horizontally. Native menu zoom, physical display scaling, installed Windows browser behavior, Narrator speech, exhaustive keyboard traversal and native print preview require independent Windows observations. Keep the applicable WIN-02 and WIN-03 decisions BLOCKED.

The archive contains 35 sanitized probe logs. Run verify.py against the freshly extracted R3 folder to reproduce the aggregates and check recorded HTML hashes. The integrity check establishes consistency with the retrieved candidate. It does not authenticate the publisher.
