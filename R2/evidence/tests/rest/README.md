# Developer reference checks for Flexible Dice R2

These development tests exercise both forms in all three editions. They require a known, disposable test copy offline. They compare full displayed paths and addresses to public examples computed independently with mnemonic 0.21, embit 0.8.0 and eth-keys 0.8.0. The Ethereum library requires an installed Keccak backend. The scripts use isolated browser contexts, block service workers, deny nonlocal requests and WebSockets, and keep comparison data in memory. They leave inspection, device, clipboard, export and transaction operations unused. No physical Windows, screen-reader or network-isolation conclusion follows.

## Running

Use installed Node 24, Playwright 1.63 with local Chromium 153 and Firefox 155, Python 3.12 and the listed local packages. Set OFFLINE_PYTHON to the absolute Python executable path. Run from this directory with the fully extracted collection as the first argument. The first argument must contain B2, B3 and B4 directories. Quote paths containing spaces. Use new filenames for every attempt.

    node pairs.cjs "$EXTRACTION" R2 pair-report.json
    node extended.cjs "$EXTRACTION" R2 reference-report.json
    node limits.cjs "$EXTRACTION" R2 limits-report.json
    python3 summary.py pair-report.json reference-report.json limits-report.json
    python3 check_records.py pair-report.json reference-report.json limits-report.json

Use R1 as the second argument to pairs.cjs against the pinned original to repeat the baseline. The final check_records.py helper requires complete R2 records. A failing assertion produces a nonzero exit. The B2 guide assertion should fail on R1. The stage string is a run label, so verify the input against its manifest first. For complete runs leave ENGINE and PILOT unset. A single-browser extended run accepts ENGINE=chromium or ENGINE=firefox. PILOT=1 exercises B2 and B4 Expert only. The independent Windows audit must use both assigned browsers and apply the full separate scope.

## First attempts and limits

- R1 pair checks in Chromium 153 reproduced the incorrect guide on every B2 trial. System Chromium 156 blocked local file URLs by administrative policy before startup. That policy was left intact. A WebKit 26.6 local routing pilot intercepted 96 local worker blob requests. No external request was identified. Allowing local blob routes in a repeat removed the denials but did not restore worker execution. Both WebKit pilot runs were inconclusive for this task.
- Firefox 155 stalled creating its first page in the restricted process sandbox. The developer reran the same local-only, offline checks in an authorized process without the enclosing filesystem sandbox. The final baseline uses Firefox 155 and Chromium 153. The system Chromium and WebKit pilot records do not contribute to the two-engine comparison. An early Explore selector probe expected a words field before acknowledging blank practice. The scored harness uses explicit consent and the public example.
- A trial marked complete reached the end of its script. Check failed assertions, interruption markers and counters independently. A failed guard or missing comparison never becomes a pass merely because the trial completed.

The comparison-source selector tests UI classification against disposable examples. A test match cannot establish real ownership or independent trust. No published trial contains user inputs or displayed public-account data.

## Evidence index

1. 01-r1-local-policy.json preserves the first Chromium trial including the system-browser local file restriction.
2. 02-r1-local-workers-filtered.json and 03-r1-local-workers-exempted.json retain the WebKit limitations above. The requests field in the early filtered run counts denied URLs including local blobs. Use the protocol observation above when interpreting that counter. No external transfer was observed.
3. 04-r1-pairs.json retains the scored two-engine reproduction. Of 848 assertions, 840 succeeded and eight identified the B2 documentation mismatch. The previously trusted comparison remained guarded in every trial. All 384 complete path and address comparisons agreed.
4. 05-r1-reference-pilot.json is a supplemental R1 Chromium pilot on Expert in B2 and B4. All 629 assertions and 412 full path and address comparisons agreed. The trial used a shorter timeout than the full run.
5. 06-r2-pairs.json is a fresh application-package repeat of the two-engine trial. Four B2 repeat observations supplement 12 assigned combinations. All 848 assertions and 384 exact path and address checks agreed. The larger timeout accommodates concurrent browser activity without changing an expectation.
6. r2-inputs.json identifies the application ZIP and the hashes of the six HTML pages and three guides read in this lane. See COUNTS.md for the distinction between observations and assignments.
7. 07-r2-supplement-interrupted.json records an extra REST-02 range probe interrupted in harness setup across all 12 combinations. The first driver used the same local name for the start of the range and the startup function. This raised a JavaScript ReferenceError before navigation. A variable rename to rangeStart corrected the harness. No application code or expectation changed. The primary REST-02 assignments run independently in extended.cjs.
8. 08-r2-limits.json contains the corrected endpoint probe. All 12 trials completed. The 156 checks passed, including 720 exact path and address comparisons and 36 rejected overflows. The same application bytes were used in both attempts.
9. 09-r2-reference.json covers the extended workload. All 3,452 assertions and 2,398 path and address comparisons passed. The combined ZIP and nine tested file hashes still agreed after the final runs.

## Final developer observations

| Lane | Assertions passed | Exact path and address matches |
|---|---:|---:|
| Pair and documentation tests | 848/848 | 384/384 |
| Extended Restore and Explore tests | 3,452/3,452 | 2,398/2,398 |
| Additional final-range checks | 156/156 | 720/720 |
| Total | 4,456/4,456 | 3,502/3,502 |

These are local developer observations from Chromium and Firefox, including repeated B2 trials. Some public examples recur. Each row comparison forms part of a test assertion. Do not add the two columns together or treat them as independent Windows counts. The Windows audit used its own case sampling and a different number of observations.
