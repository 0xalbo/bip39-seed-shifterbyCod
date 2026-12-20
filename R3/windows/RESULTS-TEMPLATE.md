# Independent Windows audit · Flexible Dice R3

Use a working copy outside the checkout. Replace the guidance with your observations. Distinguish confirmed behavior, partial verification and exclusions. Include every assignment in COVERAGE.csv and map every row ID to EVIDENCE.md.

## Test identity and scope

Record the UTC run ID, repository name and ID, application and handoff commits, all four ZIP hashes and file checks before and after testing. Record Windows build and architecture, native or VM, input locale, browser versions, isolated profile conditions, Windows scaling and actual browser zoom. Omit machine identifiers and local paths.

## First attempt and final adjudication

Fill a separate copy of this table for **each** stage. Reconcile both against the CSV. Include browser, surface and package breakdowns, repeat count and reasons. Reconcile the 361 inherited rows, 12 digital copy rows, 18 Resume rows and 12 entry copy rows separately. Distinguish affected rows from distinct underlying defects. Use PASS, FAIL, BLOCKED, NOT RUN and N/A. Mark coverage PARTIAL if blocked, unexecuted or missing evidence. A completed test can fail.

| Edition | Assigned | Pass | Fail | Blocked | Not run | N/A | Coverage | Offline practice decision |
|---|---:|---:|---:|---:|---:|---:|---|---|
| B2 Classic | 130 | | | | | | | |
| B3 Lite | 131 | | | | | | | |
| B4 Pro | 142 | | | | | | | |
| Total | 403 | | | | | | | |

## Findings and independent decisions

Report the isolated R2 controls and the R3 results for EX-DIGITAL-MANUAL, SRC-03, R2-AX-01, EX-RESUME-INPUT, EX-ENTRY-MANUAL and EX-GUIDE-EDGE. Include wall-clock boundaries, delayed mock outcomes, the safe focus target and any narrower or wider scope found. Give separate decisions on ADD-SPLIT-MASK, EX-ROLL-REVIEW, ADD-REST, R2-DIGITAL-MASK, R2-AX-01 and PC-01 through PC-07. Record the 18 inherited environmental obligations individually. Give every new finding a unique ID and include severity, impacted builds, pages, browsers, expectations, actual behavior, frequency, low-risk reproduction description, evidence references, uncertainty, contradictory evidence and suggested correction. Distinguish a regression from a pre-existing issue or intended edition difference.

## Coverage detail and outstanding obligations

- Inventory all 19 pages, both package paths, safe workflow observations, new cases outside the denominator, independently compared references, exact tool versions and counts. Report narrow version markers, contrast during theme changes, attribution limits, source and dependency provenance, archive checks and clean builds.
- Record real-time idle intervals separately from simulated time controls. Give actual keyboard, dialog and Narrator results, CSS widths, zoom, display scales, forced colors and preview outcomes.
- State physical isolation and browser offline observations separately. Include process and browser monitoring scope, attempts, successes, blocks, unexpected prompts, exceptions, persistence, file-origin restrictions and any unresolved attribution.
- Explain every BLOCKED, NOT RUN and N/A. Keep failures and repeats together. Include runtime exclusions for real material, keys, Wallet Lab, unlocking, signing, transaction preparation, broadcasting and device interaction. Exclude the separate preview and broadcaster.
- Give one recommendation per edition and the next independent work. Limit the recommendation to offline practice with disposable examples. Do not certify production readiness or real-funds use.

## Evidence map

Provide an index of the sanitized evidence. In EVIDENCE.md record every ID from W001 through W403 with its assignment, edition, surface, browser, package, test procedure, expected outcome, observations, attempt number and result for each row. Preserve every failed attempt and changed harness assumption. Keep new cases separately numbered. Explain harness corrections, environmental gaps, independent checks and precise next actions. Confirm public redaction before submission.
