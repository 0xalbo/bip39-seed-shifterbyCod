# Developer checks of the R3 Windows handoff

These checks concern the test kit. They supply no independent Windows verdict. All 403 assignments are unrun on the independent worksheet. No application code or publication commands ran in this validation.

## Inventory and validator

The four templates retain the original R2 bytes as their prefix, including headers and column order. R3 adds 42 assignments to the previous 361. The header and first 391 full records match the inventory prepared before EX-ENTRY-MANUAL expanded the matrix. The final inventory covers 49 distinct group names, all present in FULL-SCOPE. B2 has 130, B3 has 131 and B4 has 142. Brave and Edge have 195 each, with 13 static reviews. All sheets begin with NOT RUN and blank observations or references. No synthetic rows enter the published inventory.

On Linux with PowerShell 7.4.19, the first 391-row pilot rejected a valid trailing empty Repeat cell. The preliminary CSV reader had supplied one line at a time. It now parses the checked lines as one complete CSV ending in a newline. The blank pilot then reconciled. A 40-probe synthetic suite passed on the 391-row edition and the expanded 41-probe suite passed on the 403-row edition. These are different versions of the same kit tests. Do not add them to one another or to application checks. The final result records the retained prefix checks, added rows, counts and individual checks. Negative tests verify rejection. A structurally valid partial submission remains partial.

Use a Python 3 environment with assertions enabled and a local PowerShell command on PATH. From the R3 directory run `python -B evidence/tests/test_coverage.py windows` after reviewing the script. The PS environment variable can identify a local PowerShell executable explicitly. The test writes temporary synthetic CSVs outside the handoff. No GitHub authentication or network connection is needed.

## Packages and publication

Independently exercised both read-only package checkers twice in disposable staging, using application commit `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`, paths with spaces and non-ASCII characters, four extracted ZIPs, the fixture files and temporary support manifests. The combined package has 258 members. The standalone and nested editions each have 84 members. The package controls compared names, pins, member bytes, CRCs, metadata, extracted bytes, distribution and edition manifests. PowerShell rejected an extra standalone member, an altered extracted HTML file and a truncated ZIP even after regenerating the scratch download and top-level manifests. Python independently rejected that truncated ZIP. Both accepted the original files again with a synthetic file in the excluded results folder.

The three PUBLISH.md PowerShell snippets parsed without syntax errors in PowerShell 7.4.19. They were not executed. Windows execution policies, PowerShell 5.1 behavior, NTFS, authorized GitHub publication, installed browsers and native Windows observations require independent verification. A valid script does not authenticate the publisher or establish application correctness.
