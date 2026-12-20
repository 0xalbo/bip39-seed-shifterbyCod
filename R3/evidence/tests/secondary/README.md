# Supplemental R3 developer regression checks

These Linux tests cover local, experimental practice with disposable public examples. They do not exercise actual wallets, signing, camera capture, hardware access, OS clipboard use, Windows printing or browser-specific native controls. Independent Windows testing stays separate. Do not add these counts to the independent assignment totals. Several tests deliberately repeat the same behavior.

## EX-ENTRY-MANUAL

Affected surfaces are B2 Classic, B3 Lite and B4 Pro, Expert and Workbench, physical and hybrid modes, both roll entries. The group has 24 paths. The R2 review timer in the shared roll-review handler restarted during the copy interaction and on a rejected clipboard write. An exposed manual field and its preview could remain after the 30 seconds disclosed at review time. The R3 handler associates the review with its original deadline, checks it again before showing fallback and clears the review on closure. The underlying masked input remains available to the user.

* `pilot.cjs` performs normal Playwright controls on the original R2 files and on the pre-publication R3 candidate. It opens a roll review, confirms a copy, rejects the in-memory request 10 simulated seconds later, then checks at 31 and 42 seconds. The R2 failure is represented by `retired=false`. The small pilots cover B2 Expert. The full comparison covers all 24 paths. R3 pilot HTML digests must match the retrieved final files.
* `secondary-copy.cjs` uses simulated time and DOM events in the browser. It checks immediate denial of a copy requested 10 seconds into review, denial 10 seconds after an immediate request, denial after expiration, cancel with a pending write, explicit mask of the fallback and editing the reviewed input with a pending write. It checks the selection while visible, clearing the removed field and preview, preservation of drafts, lack of extra writes and closure of the review. Each full run has 144 scenarios. An early Chromium pilot has 24 scenarios on B2 Expert.
* `manual-elapsed.cjs` uses actual elapsed time in Chromium. It times the interval from the review click to notification that the panel was hidden. The clipboard mock rejects after about 10 seconds. The review must still be visible around 28 seconds, and the original draft must be masked and the preview and manual fallback cleared by inspection around 31.5 seconds. The observation window of 29.990 to 31.500 seconds accommodates click handling and callback scheduling. A browser may defer timer delivery under load or suspend a tab. This experiment cannot establish an exact hard real-time deadline, unreadability between frames, OS-level focus behavior or secure memory erasure.
* All requests to the OS clipboard are replaced before page creation. Only the exact local page is allowed by the route handler. WebSockets are blocked. Chromium and Firefox also request offline mode. WebKit uses route restrictions without Playwright offline emulation. This is application-level browser observation. It does not prove machine-wide network isolation.

## Historical and additional comparisons

`replay.py` checks that each file in the retrieved all-editions ZIP and its three inner ZIPs matches the respective extracted tree and manifest. The separate `verify_siblings.py` check also compares standalone downloads byte-for-byte against the corresponding nested ZIPs. The replay runner checks the 18 test files listed in `R2-CHECKSUMS` against the R2 regression directory, copies them into fresh scratch space and adds capability stubs to the drivers where needed. An unused debugging helper is disabled. It never modifies the applications. Each result set includes the four archive SHA-256 values, six tested HTML digests, process status and elapsed time in `run.json`. The original R2 regression files were reviewed before use. Repeat that review before execution in another environment.

* `historical` runs six earlier Python suites in Chromium on the combined distribution and embedded ZIPs. The suite inventory covers flexible dice, word checks, flows, other forms, layout and the public example. It uses offline intercepted requests to virtual .invalid locations fulfilled with local bytes.
* `combined` and `standalone` independently run the same seven Chromium jobs on copies from the two installation layouts. `physical-dice.json` is the B4 Expert regression, `options.json` records feature observations including five deliberately absent fixed-count requirements, `restore.json` covers the three Workbench forms, `known.json` contains conversion comparisons, `imports.json` covers file replacement, `races.json` covers stale work and layout, and `notation.json` records numeric syntax checks. Address comparison counts overlap the restore assertions.
* `preliminary-combined` is the earlier development snapshot before the supplemental review deadline correction. Its hashes are distinct. It is retained only for traceability. The full final combined and standalone sets have their own pins.
* Test setup initially rejected whitespace around a context declaration in the pinned restore driver before any application ran. The guard now matches the original spacing. All 18 pins and copied JavaScript syntax were checked before use.

## Reproduction

Use a fresh isolated Linux test environment with local dependencies already installed, no network, no secrets or devices, and disposable browser profiles. The development environment used Node 24.22.3, Playwright for Node 1.63.0, Python 3.12.14, Python Playwright 1.62.0, embit 0.8.0, mnemonic 0.21, eth-keys and eth-hash 0.8.0 and pycryptodome 3.24.1. Use a compatible headless Chromium binary accessible to both runtimes, plus Playwright Firefox and WebKit. Exact observed engine versions appear in the result files. Keep assertions enabled.

From the repository root, point `DIST` at the fresh extraction root with the four sibling folders `Flexible-Dice`, `B2`, `B3` and `B4`. Verify each download independently before extraction. Set `AUDIT_CHROMIUM` to the absolute headless executable and make the Node and Python dependencies available to scripts in fresh temporary directories. Use a new, empty result path for every attempt.

```sh
set -eu
: "${DIST:?}" "${AUDIT_CHROMIUM:?}"
export AUDIT_CHROMIUM
export OFFLINE_PYTHON="$(command -v python3)"
export PYTHONDONTWRITEBYTECODE=1
D=R3/evidence/tests/secondary
R=R3/evidence/results/secondary
Z=R3/downloads/Seed-Shifter-Flexible-Dice-R3-All.zip
W="$(mktemp -d)"
python3 -B "$D/verify_siblings.py" "$Z" "$DIST" "$W/siblings.json"
for mode in historical combined standalone; do
  python3 -B "$D/replay.py" run "$mode" R2 "$Z" "$DIST" "$W/work-$mode" "$W/$mode"
done
for engine in chromium webkit firefox; do
  node "$D/secondary-copy.cjs" "$DIST/Flexible-Dice" "$W/extra-final-$engine.json" "$engine"
done
node "$D/manual-elapsed.cjs" "$DIST/Flexible-Dice" "$W/manual-elapsed.json"
node "$D/scheduling.cjs" "$DIST/Flexible-Dice" "$W/scheduling.json"
node "$D/pilot.cjs" R2/Flexible-Dice "$W/pilot-all-r2.json" chromium
node "$D/pilot.cjs" "$DIST/Flexible-Dice" "$W/pilot-all-rc2.json" chromium
# Validate the published developer evidence against the extracted files.
python3 -B "$D/summarize.py" "$R" R2/Flexible-Dice "$Z" "$DIST"
```

The scheduling companion sets ordinary 30-second timers immediately before and after clicking the same B3 Workbench review. It also records click cost and the app closure notification from the same browser event loop. It inspects a separate observation and cannot attribute a delay in an earlier trial to a particular cause. The summary verifier checks the published first-attempt and repeat records, including the retained late case. A clean independent test run need not reproduce the same scheduling outlier.

Append `pilot` after the engine name to repeat the narrow synthetic cases. The main entry points require unique output names. Keep interrupted attempts separate. The Python replays expect the R2 test tree from commit `627ff956a4af7cb658324a940c06071340eceae5`. The final R3 package source is `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`.
