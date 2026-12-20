# Independent full Windows audit · Flexible Dice R1

Replace all instructions with observed facts. Save as REPORT.md outside the checkout. Mark the run PARTIAL if any required work is outstanding.

## Identity and test conditions

Record UTC date, run ID, repository ID, candidate commit, handoff commit, combined and three standalone ZIP hashes, file comparison and integrity results. Record Windows version/build and architecture, native or VM, exact Brave and Edge versions, profile isolation, zoom, display scales, input locale and offline conditions. No personal names, device identifiers or machine paths.

## Per-edition decisions

Give one verdict per edition and a short rationale. Distinguish the quality of coverage from whether the tests passed. A completed run can contain failures.

| Edition | Planned | Pass | Fail | Blocked | Not run | N/A | Coverage | Offline practice recommendation |
|---|---:|---:|---:|---:|---:|---:|---|---|
| B2 Classic | 96 | | | | | | | |
| B3 Lite | 97 | | | | | | | |
| B4 Pro | 108 | | | | | | | |

Break down results by browser, page and static review. Include the 19-page inventory, supporting independent reference names and versions, comparisons, first failures and repeat outcomes. Identify what could not be checked. Explain every N/A.

## Findings beyond the seven corrections

Include new findings, severity, affected edition, page and browser, impact, repeatability, sanitized reproduction steps using fixture names, expected and actual behavior, evidence ID and proposed correction. Separate pre-existing behavior from demonstrated regressions and intentional edition differences. Distinguish environment limitations. Document conflicting evidence.

## PC-01 through PC-07

Give an individual decision for each correction, with affected editions and evidence IDs from COVERAGE.csv. Flag any reopened or partially resolved finding.

## Coverage gaps and next steps

List exclusions, including the runtime limits on key, signing, device and transaction paths. Name residual uncertainty, missing references and follow-up tests. Limit recommendations to offline disposable practice.

## Evidence index

List the case and evidence IDs in EVIDENCE.md, independent methods, added cases and retest history. Confirm that the submitted material is sanitized for a public repository.
