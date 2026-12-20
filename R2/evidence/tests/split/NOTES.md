# Split and Combine regression procedure

Only use the pinned application extracts and public zero-entropy examples. The test constructs the 12- and 24-word public fixtures in memory. Each run generates fresh disposable shares. Neither the fixtures nor the generated records are written to the result files.

## Order of tests

1. Run `node baseline.cjs R1/Flexible-Dice baseline.json` on a clean R1 checkout. Each original, revealed share, transcription and reconstruction field is compared in memory after Hide and Resume. A visible count is an R1 defect observation. No share payload is logged.
2. Run `node targeted.cjs R2/Flexible-Dice chromium targeted-chromium.json` on the R2 test build. Retain interrupted attempts. See the separate Firefox startup observation.
3. Run `node suite.cjs "fresh combined extraction" chromium final-chromium.json` and again with `firefox final-firefox.json` as the last two arguments. The extraction is the folder containing B2, B3 and B4. Choose fresh output paths. Both runs use all six forms and both lengths. Page SHA-256 identifies the tested bytes. Compare the results and failures rather than simply counting files.

Use Node with Playwright and matching local browsers. Set OFFLINE_PYTHON to the Python executable with Pillow 13.0.0 and zxing-cpp 3.2.2 for targeted tests. The final test also requires mnemonic 0.21 and shamir-mnemonic 0.3.0. The reference decoder and recovery check use local pipes only. No application code or Web Crypto behavior is overridden. Both browsers use offline contexts, an exact file allowlist, denied sockets and blocked service workers.

## Interpretation

Each final row exercises the public original, uncommitted suggestions, the previous disclosure, each transcription, two individually revealed reconstruction fields and the restored phrase. The checks include repeated concealment, simulated idle, simulated visibility and focus changes, QR dismissal, active and covered Clear, Undo, mode changes, navigation and reload. Re-opening and focus are verified. Accessible and visible text are checked in memory before each draft is reopened.

Each row includes reversed 2-of-2, all three 2-of-3 pairs, incorrect transcriptions, missing, duplicate and mixed pairs, and a separate two-QR rehearsal. The five successful reconstructions are compared with the original. The final suite independently recovers the five pairs with shamir-mnemonic and re-encodes them with mnemonic. Two QR payloads per row are compared with ZXing and imported via a local PNG input. Print is intercepted in print media mode to check the single-share CSS and reset. No printer, physical camera, device or clipboard is used.

Fast-forwarded time and synthetic visibility events here supplement the real-time series. They do not establish physical tab behavior, actual printing, Narrator performance, browser memory erasure, hardware compatibility, randomness quality or production safety. Compare the real Windows behavior independently.

## Firefox delivery control and repeats

The first packaged parallel Firefox run (`final-firefox.json`) stopped early on 11 of 12 rows. Six 24-word rows stopped on a compound check for an intact covered original plus its reveal button. Four 12-word rows stopped on the analogous transcription check. One stopped while waiting for prefix suggestions. One finished. Zero page errors and no rejected network requests were recorded. The combined assertions in this first attempt do not establish which condition failed. The observations are retained.

An isolated transcription test on B2 Expert found the previously entered share intact, concealed after both cycles and accompanied by the correct reveal button. For a reproducible driver control, use `node delivery.cjs "fresh combined extraction" delivery.json`. The parallel Firefox calls to fill the demo field with a 24-word public record returned while the original 12-word demo was still present in both contexts, **before** Hide. The isolated call delivered the 24-word input. All three preserved the actual value and kept it covered after two cycles. This is a driver setup problem. It does not show that Hide changed the data. The control cannot retroactively diagnose each prior interrupted row.

Rerun on one Firefox page at a time. Use the same environment as for the final suite.

    node isolated.cjs "fresh combined extraction" firefox isolated-firefox.json
    node advanced.cjs "fresh combined extraction" firefox advanced-firefox.json

The serial control uses programmatic local UI events with fixture delivery assertions and observes retained value, hidden state, availability of explicit reveal and exact recovery separately. The normal Split matrix includes four independent recoveries and two independent QR decodes per edition, form and length. The separate advanced control runs both lengths per edition and form. It includes QR import and in-memory print media checks, another independent recovery and another two independent QR decodes per length. Counts from different drivers overlap. Keep the interrupted first result and report serial control totals separately. On Windows repeat with installed browsers, native focus and ordinary keyboard input. Check actual input delivery before assigning a failure to the application.

Run `python summarize.py "fresh combined extraction" "result folder"` to reconcile counts and verify final page hashes. An optional third argument is the separately retained intermediate test-build folder. The early targeted results apply to intermediate bytes only. They never substitute for the final package tests. The script treats any incomplete serial control as unresolved.
