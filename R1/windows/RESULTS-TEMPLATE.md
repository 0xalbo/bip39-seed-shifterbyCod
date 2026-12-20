# Independent Windows retest · Seed Shifter R1

Record the application and handoff commit SHAs, repository ID, date, Windows edition/build, architecture, native or VM, browser versions, offline setup, scaling, zoom and locale. Record the combined and three standalone SHA-256 values plus manifest checks. Omit personal names and machine paths.

## Correction matrix

Duplicate rows per edition, form and browser. Use PASS, FAIL, BLOCKED, NOT RUN or N/A. State the reason for any incomplete or excluded row.

| ID | Edition / form | Browser | Expected | Observed | Verdict | Evidence ID |
|---|---|---|---|---|---|---|
| PC-01 | | | Preserve entries and require a deliberate decision | | | |
| PC-02 | B4 Expert | | Empty shortcut supports Dice rolls | | | |
| PC-03 | B4 Expert | | Only a matching pair is confirmed | | | |
| PC-04 | | | One leading UTF-8 marker accepted | | | |
| PC-05 | | | Earlier disclosures stay covered | | | |
| PC-06 | B4 Expert | | Accurate 99-roll warning on replay | | | |
| PC-07 | | | ASCII negatives and required shift hint | | | |

## Regression inventory

Keep original and added cases separate. Include the total planned, run, passed, failed, blocked and skipped, and retain first attempts alongside repeats.

| Case / suite | Edition | Browser | First run | Repeat | Evidence / limitation |
|---|---|---|---|---|---|

## New findings

For each finding record a unique ID, severity, impact, affected files, sanitized steps using fixture filenames, expected outcome, actual outcome, repeatability and suggested correction. Distinguish confirmed regressions from issues with no previous comparison.

## Recommendation

State what the evidence supports for offline disposable practice, remaining blockers, missing coverage and the next independent retest. Exclude conclusions about real-funds safety.
