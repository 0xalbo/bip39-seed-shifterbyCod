# Flexible Dice R3 broad developer regression

These Linux checks cover the existing PC, dice, recovery, privacy, split, creation, QR, guides, word list and edition workflows. The browser column in the older worksheet remains the responsibility of the independent Windows auditor. The developer cross-reference records which local engine exercised each equivalent case. Independent verification remains pending.

## Inputs

* Use the R2 harness sources in R2/evidence/tests and the R2/windows/fixtures public files at repository commit 627ff956a4af7cb658324a940c06071340eceae5. The R3 wrapper checks the pinned R2 evidence manifest, each test file and the four fixture hashes before it runs.
* Use the four R3 downloads from repository commit 4f197b7e4a10f761404bb6fdd7c198e1f6a76310. Separately verify each ZIP hash, extracted manifest and standalone equality. The working tree sent to run.py contains the extracted Flexible-Dice combined directory and the three independently extracted B2, B3 and B4 directories as siblings.
* Read R2/evidence/HARNESS.md and review all scripts before use. Only use disposable, public and synthetic examples in an offline environment with no personal browser profile or real wallet material. Input and reference computations stay in the isolated test processes. No hardware, signing, transfers, key inspection, real clipboard or live Wallet Lab operations are used here. Clipboard denials and print callbacks are simulated. Generated examples are disposable.
* Prepare existing local Node 24 and Playwright 1.63.0 with Chromium 153.0.8010.12, Firefox 155.0 and WebKit 26.6. Set NODE_PATH for resolution in a scratch copy. Set OFFLINE_PYTHON to an absolute Python path with mnemonic 0.21, embit 0.8.0, eth-keys 0.8.0, a Keccak backend, Pillow 13.0.0, zxing-cpp 3.2.2 and shamir-mnemonic 0.3.0. The last dependency is used by the split drivers and can also be supplied via PYTHONPATH. Use an unsynced private scratch directory and per-run disposable HOME and TMPDIR with a separate local PLAYWRIGHT_BROWSERS_PATH. The recorded Firefox run used an authorized isolated process outside the restrictive workspace process sandbox because opening a page stalled inside it. The browser controls deny external requests. WebKit uses local allow-list routing because offline emulation blocks these pages on that engine. These are browser-level checks. They cannot establish host isolation, Windows policy, real user clipboard behavior or hardware support.

## Reproduction

Set R2 to the verified R2 directory, APPS to the fresh extraction parent described above, OUT to an empty scratch directory and TESTS to this directory. Use a new destination for each run and preserve interrupted attempts. Run sequentially on a quiet host.

```sh
python3 -B "$TESTS/run.py" "$R2" "$APPS/Flexible-Dice" "$OUT/combined-chromium" combined chromium
python3 -B "$TESTS/run.py" "$R2" "$APPS/Flexible-Dice" "$OUT/combined-firefox" combined firefox
python3 -B "$TESTS/check.py" "$OUT/combined-chromium" "$OUT/combined-firefox"
```

The wrapper copies pristine inputs to a new scratch location and compares bytes before and after the runs. A list of driver names may follow the engine argument. The separate R3 adjudication uses sanitized reports only. Raw process streams, browser profiles and test inputs should stay out of the handoff. Check the structured reports with check.py even when the process exits normally. This checks required cases and expected counts, blocked network and error counters, page identities, independent comparisons and concealment expectations. Read the underlying reports and resolve any failure before adjudication.

The wrapper reuses the pinned R2 checks. In the isolated scratch copy of the Restore drivers it only permits an R3 label and selects the requested single engine for the pair test. It uses the R2 serial fixture controls for Firefox. Creation in both engines and the Firefox QR lane use the R2 DOM control mode where supported. This mode checks visibility, disabled state and delivery before accepting a programmatic action. Other interactions still use Playwright. Split on Firefox uses the separate R2 isolated and advanced controls, addressing unreliable concurrent fixture delivery previously observed in Firefox. The roll and digital drivers run Chromium and guarded WebKit together under the Chromium job. No scenario was removed from the imported checks.

Named assertions are the values in the existing test and check dictionaries. A test can cover multiple path comparisons. Launch, privacy and guide probes are reported separately as screens and controls without manufacturing extra named assertions. Test counts cannot be added to independent Windows assignments. The SESSION-01 and R2-DIGITAL-MASK reports in this lane are only the inherited checks. Consult the separate wall-clock, network, tab visibility and new disclosure evidence for the complete R3 observations.

## Standalone controls and cross-reference

The standalone jobs select only independently extracted B2, B3 and B4 files, with no combined launcher in the job tree. Browser contexts are new for every job. The R3 developer evidence also covers navigation, separate ZIPs and Watch only elsewhere.

```sh
python3 -B "$TESTS/run.py" "$R2" "$APPS" "$OUT/standalone-chromium" standalone chromium pairs limits extended guides pc05 imports dice shift
python3 -B "$TESTS/run.py" "$R2" "$APPS" "$OUT/standalone-firefox" standalone firefox pairs limits extended guides
python3 -B "$TESTS/check.py" "$OUT/standalone-chromium" "$OUT/standalone-firefox"
python3 -B "$TESTS/consolidate.py" "$APPS" "$OUT" "$OUT/index" "$R2/windows/COVERAGE.csv"
```

The consolidator checks every scored driver against the expected surface inventory, test counts and final page hashes before making assignment links. The original worksheet supplies case names, surfaces and browser responsibilities only. IDs are the original one-based W row numbers. The column Standalone identifies extra controls on the second layout. It does not imply duplicate Windows assignments. The combined controls are linked once per original assignment. The independent auditor should use the new unfilled Windows inventory, never any developer status.

Round two targeted data is preserved separately. The development copy was an intermediate candidate. It preceded the additional physical and hybrid manual-copy deadline edit. These files do not certify final bytes. The scratch launcher ran the targeted Node drivers directly except the pair harness. The first shell setup for roll and split was blocked before either page opened. The path was corrected, the same checks were run, and their setup and final records were retained. To repeat this selection on an available candidate, pass its combined directory, a fresh destination and the arguments `targeted chromium digital pc05 imports dice shift roll split pairs` to run.py.
