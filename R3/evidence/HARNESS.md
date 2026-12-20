# Developer testing • Flexible Dice R3

Start with the [findings](../R2-TO-R3-FINDINGS.md), [developer report](../downloads/Seed-Shifter-R3-Report.md) and [static review](REVIEW.md). The independent Windows assignment and publication instructions are [separate](../WINDOWS-AUDITOR.md). All Windows assignments start NOT RUN. Observations here are from Linux developer runs on disposable inputs. No Windows verdict is imported or asserted.

## Three phases and identity

1. Verified the R2 input, the original Windows reports and the nested editions, then reproduced R2 problems. Read the [R2 independent records](../../R2/windows/results/20261220T032313Z/) for the installed-browser comparison. The R3 suites record their own controls.
2. Ran isolated and integrated pilots. Early candidates predate the guide and physical review corrections. Read the phase and input hashes in each suite. [Root pilot records](results/pilots/) include the first static comparisons, a setup-only idle probe, file navigation and browser-level network observations. Only the final wall-clock series tests session deadlines.
3. Built twice, compared all outputs and fetched GitHub application `4f197b7e4a10f761404bb6fdd7c198e1f6a76310` into a new checkout. Extracted all four archives separately and compared their members. [integrity.json](results/integrity.json) pins the file bytes. The final browser work uses fresh extracted archives and verified copies, including an unsynced Unicode path. Pilot successes never replace missing final checks.

## Reading the counts

- [DEVELOPER-COVERAGE.csv](results/DEVELOPER-COVERAGE.csv) has the 403 inventory identities in order. The Browser column is the **assigned Windows target**. Observed and [EVIDENCE-INDEX.csv](results/EVIDENCE-INDEX.csv) give the actual platform and relevant files relative to this results directory. No Brave or Edge installation ran here. PASS means the cited Linux checks for that developer row completed with the expected result. It cannot close a Windows assignment.
- In general the first slot uses Chromium. The second uses Firefox or WebKit according to the driver. Some cases also have a common Chromium elapsed or tab control, additional WebKit probes, simulated clocks, CSS print checks or a static boundary assessment. Only browser print layout and simulated callbacks are covered here. All native previews, live speech, native zoom and scale, connected-host comparisons, actual device APIs and hardware compatibility remain outside these results.
- First is the initial final-package assessment for that row, including applicable unsuccessful attempts. Final uses the adjudicated repeat if present. Related initial pilot, timing, environment and extra-case results remain in their own reports. Multiple assertions can exercise one row, and many rows may share a suite. Do not add assertion counts, timing trials, case groups and assignment totals. Another version's successful result never resolves a missing observation.
- All 18 inherited environmental cases and six native extraction cases remain BLOCKED. The six second-engine R3-DIGITAL-COPY cases also retain an unresolved trusted foreground change. Synthetic blur is a control only. For those rows the mask, denial and timeout assertions passed. The first standalone method expectation was wrong for both B4 Expert slots. Testing remains incomplete where the independent event could not be observed. Review [the Windows kit checks](WINDOWS-KIT.md) for the separate 403-row validator.
- First-party scripts validate evidence structure and expected outcomes. Manual review still matters. Counts do not prove independence, guarantee privacy, demonstrate professional review or certify use with funds.

## Environment and safety

Linux, CPython 3.12.14 and zlib 1.3.2, Node 24.22.3, Acorn 8.18.0, Playwright for Node 1.63.0, Python Playwright 1.62.0, Chromium and Chrome for Testing 153.0.8010.12, Firefox 155.0 and WebKit 26.6. The separate build control used Python 3.13.5 with zlib 1.3.1. Windows helper validation used PowerShell 7.4.19 on Linux. Version strings are engine reports. An operating system Chromium 156 zoom diagnostic was refused by browser policy. The restriction remained in place.

Review every script, fixture source and dependency before execution. Use only an isolated test host with no wallet, no user profile data and no network. Prepare local, independently verified tools before isolation. Set NODE_PATH to your isolated test modules, PLAYWRIGHT_BROWSERS_PATH to the matching Playwright cache, and use fresh HOME, TMPDIR and output folders. Keep browser and Python dependencies outside the checkout. The pinned [Acorn dependency](tests/checks/package-lock.json) is for analysis only. See the individual suite guides for Python reference libraries and required environment variables. Application ZIPs have no test dependency.

No user wallet material, real keys, physical devices, account unlocking, private-key inspection, Wallet Lab runtime, transfers, transaction preparation, signing or broadcasting. Clipboard behavior uses local mocks. No live camera, printing, or saving sensitive examples. The test profile is disposable and exports are checked in memory. Only public application archives may be saved for hash comparison.

Browser offline emulation, request interception, disabled permissions, local deny proxies and page-level counters vary by driver. Firefox startup in the restrictive execution sandbox sometimes stalled. Separate authorized runs used isolated test processes. WebKit worker interception interferes with local Blob worker loading, so the navigation control uses a dead loopback proxy with original CSP and request observation. None establishes machine-wide isolation. The visibility driver uses a private local pipe and a fresh profile. It is a specialized container test with Chromium process sandboxing disabled in that isolated run. Do not use it on a personal computer. Use the native Windows instructions and keep host protections enabled.

## Reproduction and validation

Read [REBUILD.md](REBUILD.md) and verify the checkout, packages, helper scripts and manifests first. The R2 baseline and harnesses are included in this full checkout. No attachments are required. Each new run needs its own empty scratch tree. Retain interruptions even when you retry. Use absolute paths. The commands below assume the repository root, with APP pointing to the combined extraction containing index.html and with the B2, B3 and B4 standalone extractions as its siblings. OLD is the independently unpacked, verified R2 combined folder. Use a second set under a Unicode path for navigation. Use assertion-enabled Python.

```sh
set -eu
T="$PWD/R3/evidence/tests"
V="$PWD/R3/evidence/results"
O="$(mktemp -d)"
node "$T/checks/static.cjs" "$OLD" "$APP" "$O/static.json"
python -B "$T/checks/notices.py" "$OLD" "$APP" > "$O/dependencies.json"
node "$T/checks/navigate.cjs" "$APP" R3 chromium "$O/nav-c.json"
WEBKIT_LOCAL_PROXY=1 node "$T/checks/navigate.cjs" "$APP" R3 webkit "$O/nav-w.json"
node "$T/checks/network.cjs" "$APP" chromium "$O/net-c.json"
node "$T/checks/network.cjs" "$APP" firefox "$O/net-f.json"
node "$T/checks/restart.cjs" "$APP" "$O/restart.json"
node "$T/checks/idle.cjs" "$APP" "$O/idle.json" wall
```

The optional Linux container controls require the full Chrome for Testing binary. The tabs driver uses its Playwright cache. The visibility driver takes an absolute Chrome executable as its first argument. Supply only a clean isolated test environment. Where unavailable leave these observations BLOCKED.

```sh
node "$T/checks/tabs.cjs" "$APP" chromium "$O/tab-c.json"
node "$T/checks/visibility.cjs" "$CHROME" "$APP" "$O/visibility-real.json"
```

- [Broad tests](tests/broad/README.md) reuse the hash-pinned R2 drivers, including their independent offline reference implementations. See [R2 harness notes](../../R2/evidence/HARNESS.md). Run the packaged Chromium and Firefox sets and the separate standalone checks. The new wrapper copies drivers to scratch and verifies the older inputs before use.
- [Digital tests](tests/digital/README.md) include mock denial, selection, expired and reversed promises, configuration changes, elapsed time and actual tab or window transitions. [Keyboard tests](tests/focus/README.md) include both direct QR closure and covered Resume. [Physical review and supplementary tests](tests/secondary/README.md) include the preserved outlier and historical controls. [Presentation tests](tests/visual/VISUAL.md) include the measurement definitions and linked limitations.
- Read [initial and repeat notes](results/secondary/ATTEMPTS.md), [presentation observations](results/visual/VISUAL-RESULTS.md) and the individual test guides. The first secondary summary invocation pointed to the R2 parent instead of the extracted application folder. The corrected input is R2/Flexible-Dice. The navigation checker initially expected three archive links. Inspection found two links per edition. It now checks all six against their exact target frequencies, filenames and digests. Reading a partial navigation or elapsed report before the other process finished also failed the offline evidence check. No incomplete file counts toward the totals.

To check the published evidence without executing the applications, use the following after reviewing the validators. The checks of historical failures expect the actual archived results, including the failed first attempts. Do not expect fresh elapsed times or a fresh run to recreate those exact harness failures.

```sh
(cd "$V" && python -B "$T/check-core.py" && python -B "$T/check-changes.py")
python -B "$T/visual/verify.py" "$APP"
python -B "$T/secondary/summarize.py" "$V/secondary" R2/Flexible-Dice R3/downloads/Seed-Shifter-Flexible-Dice-R3-All.zip "$(dirname "$APP")"
python -B "$T/coverage.py" "$O/reconciled"
cmp "$O/reconciled/DEVELOPER-COVERAGE.csv" "$V/DEVELOPER-COVERAGE.csv"
cmp "$O/reconciled/EVIDENCE-INDEX.csv" "$V/EVIDENCE-INDEX.csv"
```
