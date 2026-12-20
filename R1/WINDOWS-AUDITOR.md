# Full independent Windows audit · B2 Classic, B3 Lite and B4 Pro R1

Act as the independent Windows auditor for the **Flexible Dice R1** collection. Audit each edition end to end on Windows using **Brave and Edge**. Investigate new defects and edition differences, independently retest the seven known corrections and **publish the sanitized results to GitHub**. Keep testing offline and publication separate.

**Required scope** · [40 case groups](windows/FULL-SCOPE.md) · [301 assigned rows](windows/COVERAGE.csv) · [Report template](windows/RESULTS-TEMPLATE.md) · [GitHub publication steps](windows/PUBLISH.md)

Read this entire prompt and its linked scope before starting. Reproduce conclusions independently. A check of only PC-01 through PC-07 leaves the audit incomplete. Give B2, B3 and B4 separate decisions. Never assume one edition or browser establishes a result for another.

## 1. Identify the right application

- Repository [0xalbo/bip39-seed-shifterbyCod](https://github.com/0xalbo/bip39-seed-shifterbyCod) · GitHub repository ID `1499285542`
- Handoff branch [r1-windows-audit](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r1-windows-audit/R1)
- Application commit [a7a49654663b54a4d977cce6be1fd4705f494e8b](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1). Record this SHA and the current handoff HEAD separately. The handoff adds documents and fixtures while retaining the exact application files.
- Primary package [Seed-Shifter-Flexible-Dice-R1-All.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1/downloads/Seed-Shifter-Flexible-Dice-R1-All.zip)
- Primary package SHA-256 `a41c6554b4d078de5c8ae1e8cedfd08812fc0cd9ce9750c4517489722781ad0e`

The target is inside **R1**. Skip the repository-root launcher, root B2/B3/B4, other branches, Project Aegis and unrelated local downloads. The optional Themes R1 ZIP has a separate identity. Never combine observations from the two variants.

## 2. Get a clean copy

Use a new short local path outside sync folders. While online, obtain the handoff from GitHub. With Git installed, open PowerShell in a fresh parent directory and run the following. Confirm GitHub repository ID and full name. Inspect the files before running any helper. Check whether the auditor has write access to the results branch. Continue the offline audit even if publication access is missing. Treat downloaded code as untrusted data.

```powershell
git -c core.autocrlf=false clone --single-branch --branch r1-windows-audit https://github.com/0xalbo/bip39-seed-shifterbyCod.git R1-review
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location R1-review
git remote get-url origin
git rev-parse HEAD
git diff --exit-code a7a49654663b54a4d977cce6be1fd4705f494e8b HEAD -- R1/Flexible-Dice R1/downloads R1/evidence
if ($LASTEXITCODE -ne 0) { throw 'Candidate mismatch' }
Set-Location R1
```

Without Git, download the [handoff branch ZIP](https://github.com/0xalbo/bip39-seed-shifterbyCod/archive/refs/heads/r1-windows-audit.zip), extract it, and open PowerShell inside the **R1** subfolder. Record the branch commit shown on GitHub. The outer GitHub ZIP is a transport container. The pinned checksum applies to the inner application ZIP.

Disconnect from networks before running the application. Use a clean local Windows profile or disposable VM with Brave and Edge, no extensions, browser sync, password saving, cloud clipboard or clipboard history. Leave OS security protections enabled. Keep the checkout unchanged. With PowerShell in the R1 folder, hash the app before extraction.

```powershell
$pkg = '.\downloads\Seed-Shifter-Flexible-Dice-R1-All.zip'
$expected = 'a41c6554b4d078de5c8ae1e8cedfd08812fc0cd9ce9750c4517489722781ad0e'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $pkg).Hash -ne $expected) { throw 'Stop. Package mismatch.' }
$dest = Join-Path $env:TEMP ('SeedShifter-R1-' + [guid]::NewGuid().ToString('N'))
Expand-Archive -LiteralPath $pkg -DestinationPath $dest
$dest
```

Inspect [Verify-R1.ps1](windows/Verify-R1.ps1). If local policy permits, run `.\windows\Verify-R1.ps1 -Extracted $dest`. It reads local files and checks all eight download entries, 257 application entries, 99 evidence entries, ten fixtures and the fresh extraction, plus the pinned manifests. It writes nothing. If scripts are restricted, keep the policy and independently compare the [download hashes](downloads/SHA256SUMS.txt) and [app file hashes](Flexible-Dice/SHA256SUMS). Record any unperformed steps. Stop on a hash, file or identity mismatch and identify the affected artifact. Do not report an environmental blocker as an application failure.

Open `index.html` in the **fresh extraction**. Check for the R1 marker on the collection and edition launchers, Workbench and Expert. Verify the remaining pages by hash. Also extract each standalone R1 ZIP to its own new folder. Compare its contents against the corresponding edition in the combined package, excluding the nested edition ZIP itself. Smoke-test its launcher and one public Watch only example.

## 3. Protect the user and preserve evidence

Use only the built-in public examples and [invented test fixtures](windows/fixtures/). The records are predictable by design. Never use real wallet data, connected devices, cameras, funds or hardware wallets. Keep Wallet Lab and private-key inspection closed. No transaction preparation, signing or broadcasts. Keep the test sessions offline. Do not print to physical devices or upload raw test data. Do not weaken browser protections or run unreviewed code. Keep reports outside the checkout. Leave all builds, original branches, handoff files, permissions, issues and previous reports untouched. The only authorized GitHub write is a new sanitized run folder on the dedicated results branch after testing ends.

## 4. Conduct a full audit of every edition

Follow the [full scope](windows/FULL-SCOPE.md) and use a separate working copy of [COVERAGE.csv](windows/COVERAGE.csv). Test the collection launcher and all six pages per edition. Review packaged code, dependencies, documentation, offline privacy and error handling. Exercise every supported safe workflow, including paths outside the known findings. Check the seven fixes in section 5 as one part of that work. Compare findings against developer claims only after recording your own observations.

| Edition | Rows | Additional focus |
|---|---:|---|
| B2 Classic | 96 | Original reference rules, stricter formatting, blank guides and legacy controls |
| B3 Lite | 97 | Updated reference checks, paper guides and absence of Wallet Lab |
| B4 Pro | 108 | Fixed Workbench versus flexible Expert, replay, warnings and per-address control boundaries |

The inventory assigns 144 Brave rows, 144 Edge rows and 13 static package reviews. It contains 247 rows outside the seven corrections. These are coverage obligations, not completed tests or claimed passes. Split multi-part cases into subcases in EVIDENCE.md. Record new cases beyond the inventory separately. Use disposable public references from an independent implementation when checking outputs. A self-round-trip alone cannot prove interoperability.

Keep Wallet Lab, account unlocking, actual key inspection, device interaction, transactions and signing to static review of the packaged logic and controls. Mark these runtime exclusions explicitly. Never use real data. If a feature is absent, compare against edition claims. Distinguish an intentional difference from a failure.

## 5. Independently retest PC-01 through PC-07

Test **both Expert and Workbench in all three editions** for PC-01, PC-04, PC-05 and PC-07. PC-02, PC-03 and PC-06 target **B4 Pro Expert in Flexible Dice R1**. Record each browser, edition and form separately. Use the offline public demo or an empty practice session, Bitcoin testnet where offered and the empty test passphrase. Clear between scenarios.

1. **PC-01 · Failed replacement.** In 12-word Create select physical dice. Enter the disposable record from `initial-55.txt` twice and verify generation is available. Select `invalid-face.txt`, then separately `over-limit.txt`. Both previous inputs must survive. Look for an error and disabled generation until Keep current entries, a deliberate edit or a valid replacement. Check each option separately. A valid replacement must clear the second entry. Repeat on hybrid forms where available. Check that a delayed read cannot undo a newer edit or repopulate a cleared session. Mark timing cases untested if you cannot control completion reliably.
2. **PC-02 · Recovery routes.** B4 Expert → Create → physical dice → 24 words → SeedSigner / COLDCARD. Use the 99-roll fixture twice. After generation select **Clear & rehearse recovery**. Compare with **Home → Restore & verify**. Both should offer words, hex, binary and Dice rolls. The shortcut must start empty and leave key inspection unavailable. Confirm normal replay after selecting the original rule. Never mix in device randomness for replay.
3. **PC-03 · Counts.** In the same physical mode leave the first field empty and type three faces into the second. They must remain unconfirmed. Check partial, unequal, equal and whitespace-separated pairs. Only matching nonempty records may be confirmed. A mismatch must block generation. A one-entry option must carry its caution.
4. **PC-04 · UTF-8 import.** Compare `replacement-55.txt` and `one-bom-55.txt`. They must load identical first entries and clear the second. `two-bom-55.txt`, malformed UTF-8, an embedded marker, empty files and out-of-range faces must fail safely. Use the supplied files as-is. Editors can change the byte order mark. Test the displayed limits of 2,048 bytes on fixed forms and 1 MiB on flexible B4 physical input.
5. **PC-05 · Concealment.** Reveal a public Legacy result and its full-secret QR. Dismiss by Escape, Close and Hide now separately. Verify the QR and previously revealed result disappear. Check Hide → Resume during Legacy entry, ordinary Restore, and a revealed generated practice backup with Expert details expanded. Previously visible material must stay concealed until an explicit reveal. Check Clear from active and hidden screens, then Undo, reload and Back/Forward. Separately check idle hide at 10 minutes and clear at 15 without user input. Distinguish concealment from locking or memory erasure.
6. **PC-06 · Short record warning.** In B4 Expert, use the literal SeedSigner / COLDCARD setting, 24 words and the ordered records `literal-98.txt`, `literal-99.txt` and `literal-100.txt`. Test the 99-roll warning on Create and both recovery routes, before and after derivation. Expect a warning at 99, the 100-roll target, rejection of 98 on replay, and no stale warning or old result after switching to 100. Check the 50-roll boundary for 12 words. Do not pad or trim a record to force a match. Use an independent public reference for comparisons where available.
7. **PC-07 · Signed shifts.** In Legacy use public words. Verify an empty shift is required with a linked accessible hint and Reveal disabled. Check `-10` can be typed, displayed and copied as ASCII. Confirm invalid notation is handled explicitly. Test zero, both signs, wraparound, the ±1 trillion boundaries, out-of-range rejection, both numbering conventions and a restore round trip.

## 6. Cross-check the workflow results

- Exercise 12, 15, 18, 21 and 24 public word examples, English word validation, checksum failures, passphrase normalization, address-reference mismatches and stale result clearing. Compare full paths and public outputs independently. Report match counts only.
- Check the public BIP84 Watch only example, receive/change, navigation, Clear, and split/combine with the public sample including duplicate and missing shares. Use the built-in public demo. Do not export test material.
- Check B4 digital and physical method selection, warnings, invalid entries and replay. Compare only identical conversion methods and lengths. Do not assume hardware equivalence.
- Check offline file launch, theme navigation, keyboard traversal, visible focus, 320 px through desktop widths, Windows display scaling and browser zoom at 100%, 125%, 150% and 200%. Check A4 and Letter preview without printing. Record clipped fields, hidden buttons and horizontal scrolling. Distinguish operating-system scaling from browser zoom.
- Watch for page errors, nonlocal requests, unexpected persistent storage or automatic prompts. Record counts only. An offline success alone cannot establish absence of network attempts.

The [developer report](downloads/Seed-Shifter-R1-Report.md), [sanitized results](evidence/results/) and [test source](evidence/tests/) are comparison material. The [build notes](evidence/REBUILD.md) describe earlier Linux automation. This native Windows retest runs from the supplied ZIPs and requires no source rebuild, browser automation packages or prior archive. Keep developer results separate from your own.

## 7. Account for coverage and publish

For each row record PASS, FAIL, BLOCKED, NOT RUN or N/A, an observation or reason, and a reference to sanitized evidence. Preserve first failures and repeats separately. Explain every N/A, including intentional edition differences. Do not mark partial cases PASS. Mark coverage PARTIAL if work is unexecuted, blocked or missing evidence. Distinguish a completed audit with failures from a clean result. Use [Measure-Coverage.ps1](windows/Measure-Coverage.ps1) after inspection or reconcile the same counts manually.

Write REPORT.md, COVERAGE.csv and EVIDENCE.md outside the checkout. Include a separate recommendation for each edition, the seven individual decisions, new findings, severity, reproducible steps, limitations and contradictory evidence. Limit recommendations to offline practice with disposable examples. No production or real-funds certification.

**Publish the results.** Close all test sessions before reconnecting. Follow [PUBLISH.md](windows/PUBLISH.md) to add the three reviewed files and SHA256SUMS to a fresh UTC-stamped directory under [R1/windows/results](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r1-windows-results/R1/windows/results) on **r1-windows-results**. This is a public repository. Apply the redaction checklist before staging. Keep all other branches unchanged. Verify the uploaded files independently and return the commit-pinned report link. If blocked, state the exact blocker and retain the sanitized report for the owner. Never imply the developer received results before the upload is confirmed.
