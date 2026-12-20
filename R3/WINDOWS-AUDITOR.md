# Full independent Windows audit · Flexible Dice R3

Audit **B2 Classic R3, B3 Lite R3 and B4 Pro R3** independently. Test all **403** assignments on the exact packages below. Investigate other defects. Return separate verdicts and publish sanitized evidence to the designated public results branch. No previous results count as your observations. This audit is for offline disposable practice only.

Read these instructions and the [complete test inventory](windows/FULL-SCOPE.md), [native Windows procedure](windows/NATIVE-WINDOWS.md), [report template](windows/RESULTS-TEMPLATE.md) and [publication procedure](windows/PUBLISH.md) before acting. The entire audit kit, including the [blank coverage sheet](windows/COVERAGE.csv) and [disposable fixtures](windows/fixtures/), is in this repository.

## 1. Verify identity before downloading

- Public repository [0xalbo/bip39-seed-shifterbyCod](https://github.com/0xalbo/bip39-seed-shifterbyCod) · GitHub repository ID **1499285542**
- [R3 application commit](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/4f197b7e4a10f761404bb6fdd7c198e1f6a76310) · `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`
- [Handoff](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r3-windows-audit/R3) · `r3-windows-audit`. Record the handoff HEAD separately from the application commit. The target is **Flexible Dice R3**. Use the included R2 ZIP only for isolated controls. Exclude the repository root application, R1, Themes, Aegis, experimental previews and any separate broadcaster.
- [Independent results destination](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r3-windows-results/R3/windows/results) · `r3-windows-results`. Only a new sanitized run folder may be added after testing.

| Exact application download | SHA-256 |
|---|---|
| [Seed-Shifter-Flexible-Dice-R3-All.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/4f197b7e4a10f761404bb6fdd7c198e1f6a76310/R3/downloads/Seed-Shifter-Flexible-Dice-R3-All.zip) | `18d93031b8293e797d63eb1a5d79131f5a497c39881b7848160c5ec0f1d0e728` |
| [Seed-Shifter-B2-Classic-R3.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/4f197b7e4a10f761404bb6fdd7c198e1f6a76310/R3/downloads/Seed-Shifter-B2-Classic-R3.zip) | `4484a5e4142712be683686f2d7dc0881455e81f132cc2653a21f7f99791254b6` |
| [Seed-Shifter-B3-Lite-R3.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/4f197b7e4a10f761404bb6fdd7c198e1f6a76310/R3/downloads/Seed-Shifter-B3-Lite-R3.zip) | `419cb75519465f1543b760eade0a4e15da344f00ea026b546b4144296166044c` |
| [Seed-Shifter-B4-Pro-R3.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/4f197b7e4a10f761404bb6fdd7c198e1f6a76310/R3/downloads/Seed-Shifter-B4-Pro-R3.zip) | `f83e73f5887a53ef8e24cb4e82156ba63e45b5ac3e6146161bb6367c94a144fa` |

## 2. Obtain the kit while online

Use a clean, short, local path on a staging machine. Use a fresh folder outside synchronization services. Check repository identity, current handoff and results branches, and posting access. Read files as data. Review helper and application code before execution. Fetch approved independent reference tools and their public fixtures before isolation. Verify provenance separately. Never relax system security policy.

```powershell
$ErrorActionPreference = 'Stop'
$project = '0xalbo/bip39-seed-shifterbyCod'
$info = Invoke-RestMethod "https://api.github.com/repos/$project"
if ($info.id -ne 1499285542 -or $info.full_name -cne $project -or $info.private) { throw 'Project mismatch' }
$repo = "https://github.com/$project.git"
$candidate = '4f197b7e4a10f761404bb6fdd7c198e1f6a76310'
git -c core.autocrlf=false clone --single-branch --branch r3-windows-audit $repo R3-review
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location R3-review
if ((git remote get-url origin) -cne $repo -or (git branch --show-current) -cne 'r3-windows-audit') { throw 'Wrong checkout' }
$handoff = git rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or (git status --porcelain)) { throw 'Check the handoff checkout' }
$handoff
git merge-base --is-ancestor $candidate HEAD
if ($LASTEXITCODE -ne 0) { throw 'Missing application commit' }
git diff --exit-code $candidate HEAD -- R3/Flexible-Dice 'R3/downloads/*.zip'
if ($LASTEXITCODE -ne 0) { throw 'Application differs' }
if ((Get-FileHash -Algorithm SHA256 -LiteralPath '.\R2\downloads\Seed-Shifter-Flexible-Dice-R2-All.zip').Hash -ne '9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35') { throw 'Invalid control' }
Set-Location R3
```

If Git is unavailable, download the [handoff ZIP](https://github.com/0xalbo/bip39-seed-shifterbyCod/archive/refs/heads/r3-windows-audit.zip) and extract the full checkout including R2 and R3. Record the handoff revision before and after download and compare the inner application ZIPs with the pinned downloads. The outer transport ZIP has a different identity. If the API or branch is unavailable, independently confirm the project ID and commits before proceeding. Missing write access alone does not prevent offline testing.

## 3. Isolate Windows and verify all four applications

Use a dedicated, disposable native Windows system with **physical network disconnection before application execution** and independent monitoring. Never change a shared host. Follow [NATIVE-WINDOWS.md](windows/NATIVE-WINDOWS.md) for preparation, blocked cases, the live Narrator script, display scaling and network evidence. Use installed Brave and Microsoft Edge with fresh local profiles. Run the two browsers separately. No browser synchronization, extensions, cloud clipboard, clipboard history or saved passwords. Leave OS protections enabled. Record actual conditions.

Use only built-in public examples, documented public references and disposable practice inputs. Keep **Wallet Lab, private-key inspection, account unlocking, devices and cameras, transaction preparation, signing and broadcasts** outside runtime testing. Review restricted controls statically only. Never use any real wallet, secret or funds. Mock clipboard writes in isolation, cancel actual copies, intercept test exports in memory and cancel print preview. No physical printing. No external applications or links from the app. Preserve every checkout, package and historical result.

With PowerShell in **R3**, verify the four SHA-256 values before extraction. Use a private, short, unsynced local temporary directory. Ensure adequate space and Windows path length. Keep report files outside both the extraction and checkout.

```powershell
$ErrorActionPreference = 'Stop'
$packages = [ordered]@{
    'Seed-Shifter-Flexible-Dice-R3-All.zip' = '18d93031b8293e797d63eb1a5d79131f5a497c39881b7848160c5ec0f1d0e728'
    'Seed-Shifter-B2-Classic-R3.zip' = '4484a5e4142712be683686f2d7dc0881455e81f132cc2653a21f7f99791254b6'
    'Seed-Shifter-B3-Lite-R3.zip' = '419cb75519465f1543b760eade0a4e15da344f00ea026b546b4144296166044c'
    'Seed-Shifter-B4-Pro-R3.zip' = 'f83e73f5887a53ef8e24cb4e82156ba63e45b5ac3e6146161bb6367c94a144fa'
}
foreach ($name in $packages.Keys) {
    $zip = Join-Path '.\downloads' $name
    if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $packages[$name]) { throw 'ZIP hash mismatch' }
}
$work = Join-Path $env:TEMP ('R3-' + [guid]::NewGuid().ToString('N').Substring(0,10))
if (Test-Path -LiteralPath $work) { throw 'Use a fresh folder' }
New-Item -ItemType Directory -Path $work | Out-Null
$all = Join-Path $work 'Practice É 中'
$single = Join-Path $work 'Individual'
Expand-Archive -LiteralPath '.\downloads\Seed-Shifter-Flexible-Dice-R3-All.zip' -DestinationPath $all
foreach ($item in 'B2-Classic','B3-Lite','B4-Pro') {
    $id = $item.Substring(0,2)
    Expand-Archive -LiteralPath ".\downloads\Seed-Shifter-$item-R3.zip" -DestinationPath (Join-Path $single $id)
}
.\windows\VERIFY-R3.ps1 -Extracted $all -StandaloneRoot $single
$all
$single
.\windows\Measure-Coverage.ps1 -Coverage .\windows\COVERAGE.csv
py -3 -I -B .\windows\Verify-Archives.py
if ($LASTEXITCODE -ne 0) { throw 'Check archive verification' }
Expand-Archive -LiteralPath '..\R2\downloads\Seed-Shifter-Flexible-Dice-R2-All.zip' -DestinationPath (Join-Path $work 'Control')
```

Before executing helpers, compare the checkout against the pinned commit, independently check file hashes and read the [PowerShell verifier](windows/VERIFY-R3.ps1), [row validator](windows/Measure-Coverage.ps1) and [ZIP verifier](windows/Verify-Archives.py). The Python step uses CPython 3.9+ with zlib. The coverage helper should find 403 NOT RUN. Use [REBUILD.md](evidence/REBUILD.md) for clean builds. Start with the PowerShell verifier. It checks the handoff tree against [SHA256SUMS](SHA256SUMS) except the independent results directory, checks submanifests, compares all four ZIPs with the expected files, validates nested ZIP identity and checks the fresh extractions. Repeat after testing. Confirm unchanged Git state. If scripts are prohibited, use an independent SHA-256 tool for all the same checks. Check exact member names, no duplicates or unsafe paths, CRCs, and equality of each standalone extraction with the matching combined subfolder except the nested ZIP itself. Compare every entry in the application, downloads, evidence and fixture manifests. Stop on an identity, byte or membership discrepancy and identify the affected file. Matching hashes alone cannot authenticate a publisher.

Open the fresh collection's index.html via **file://**. Exercise all 19 pages. Smoke-test all three standalone index files, every local target, and their public Watch only examples. Use the combined copies for detailed testing after equality is established. Repeat essential behavior on the standalone path, including all three R3 groups and restoration controls in full. Keep one assignment count per row. Repeat under a simple path and a path with spaces, accented and non-ASCII characters. Record the package used for each observation.

## 4. Run the entire inventory


The [complete test specification](windows/FULL-SCOPE.md) and [native procedures](windows/NATIVE-WINDOWS.md) are mandatory parts of this prompt. Read them in full. Work on separate copies of [COVERAGE.csv](windows/COVERAGE.csv), [NARRATOR.csv](windows/NARRATOR.csv), [PRESENTATION.csv](windows/PRESENTATION.csv) and [NETWORK.csv](windows/NETWORK.csv). Read the [prior Windows report](../R2/windows/results/20261220T032313Z/REPORT.md), [evidence](../R2/windows/results/20261220T032313Z/EVIDENCE.md), [coverage](../R2/windows/results/20261220T032313Z/COVERAGE.csv) and [hashes](../R2/windows/results/20261220T032313Z/SHA256SUMS) at the included R2 results revision `627ff956a4af7cb658324a940c06071340eceae5`. R2 application `839330e935d093db5f196897c529baff2c8e2969` is the control. Keep its profile and observations separate.

**What happened in R2.** The independent Windows auditor counted 316 passes, 27 failures and 18 blocked rows after repeats. Two defects accounted for all 27 failures. The primary history could be hidden while a selected manual copy was still readable. Direct QR dismissal could pass while Resume from the separate cover lost keyboard focus. The developer identified another copy timer issue in physical and hybrid reviews and a low-contrast guide control while checking adjacent scenarios. Challenge these findings independently. A missing reproduction deserves investigation. Preserve conflicts with the earlier record. Do not assume the issue first appeared in R2.

| Edition | Inherited | Added | Total |
|---|---:|---:|---:|
| B2 Classic | 116 | 14 | 130 |
| B3 Lite | 117 | 14 | 131 |
| B4 Pro | 128 | 14 | 142 |
| All | 361 | 42 | 403 |

Run **195 Brave, 195 Edge and 13 static** assignments. Use W001 through W403 by position. Every browser row needs its own evidence. Preserve the original 301 including all 54 PC rows, then all 60 additions from R2. Run the full preservation procedures for ADD-SPLIT-MASK, EX-ROLL-REVIEW, ADD-REST including newer controls, R2-DIGITAL-MASK and R2-AX-01. Run PC-01 through PC-07 with the exact supplied [fixtures](windows/fixtures/) and prescribed surfaces. B4 Expert has flexible batches and replay. Workbench uses fixed lengths. Preserve Classic reference semantics and Lite exclusions. Check every safe path, including failures, interrupted work, recovery and rapid retries.

1. **W362–W373**. Reproduce EX-DIGITAL-MANUAL on R2. In each R3 digital form perform every lettered copy probe. Test a denial immediately and close to the deadline, successful and pending writes, late and reversed completion, manual selection, cancellation, app and browser concealment, fresh disclosure, expiry and stale callbacks. Check visual, DOM and accessibility exposure together. Recheck SRC-03 and W338–W349.
2. **W374–W391**. Reproduce R2-AX-01 and EX-RESUME-INPUT. Trace direct dismissal separately from Escape, header Hide and QR Hide followed by keyboard Resume. Test ordinary inputs and Watch only. Check accessible focus and protected state immediately, at 500 ms and 1.25 s, then with Tab and Shift+Tab. Recheck W350–W361.
3. **W392–W403**. Repeat independent EX-ENTRY-MANUAL checks on each first and second review, physical and hybrid. Challenge delayed writes around the original deadline. The copy request must never restart review time. These twelve assignments increase the proposed minimum of 391 to 403. Include guide borders, narrow version labels, archive metadata and intermediate theme frames in existing presentation and source cases.

### Required Windows evidence

Revisit all 18 R2 blockers individually. Each pair is Brave then Edge. WIN-02 requires live Narrator and manual traversal at W009/010, W105/106 and W202/203. WIN-03 requires direct browser zoom and separate actual Windows scaling at W011/012, W107/108 and W204/205. NET-01 requires physical disconnection and independently monitored DNS and connection attempts with blank controls at W013/014, W109/110 and W206/207. Use the native procedure for the grid, speech, separation of background activity, restrictions and required blocked outcomes. Emulation cannot close these cases. Also repeat the six native WIN-01 extraction cases, every applicable native A4 and Letter preview and the full elapsed timers. Observe 30 seconds, 10 minutes and 15 minutes including Extend and Resume resets. Distinguish elapsed tests from simulated time. Never print or save sensitive output.

### Independent comparisons and new issues

Use independently obtained, versioned reference implementations offline. Suitable examples include mnemonic for all 2,048 English entries, both numeric conventions, words-only lookup, lengths and checksums, embit for public Bitcoin profiles, descriptors and addresses, eth-keys for public Ethereum examples, and an independent QR decoder. Verify complete paths and public outputs in memory. Include leading zeros, binary and hex, passphrase normalization, Watch only, exact paths, known share recovery, Legacy forward and reverse shifts, dice-only replay and every supported conversion length. Compare deterministic results only under identical methods. For randomized examples verify length, checksum and documented rehearsal. State which checks only establish internal consistency. No randomness or hardware equivalence claim.

Review offline data flows, bundled dependencies, local URLs, policy hashes, generated worker code and teardown. Exercise safe failure paths, asynchronous operations, cancellation, keyboard use, navigation, recovery after errors, Clear, Undo and reload. Hunt for additional issues beyond the listed cases. Retain early failures and distinguish a driver issue from a product defect using unchanged inputs and a controlled repeat. The [native procedure](windows/NATIVE-WINDOWS.md) includes harness pitfalls, real-time idle sessions, required dialogs and separate data sheets.

## 5. Reconcile and publish

Keep the first four fields of each row unchanged. Record **Status** for the first attempt using PASS, FAIL, BLOCKED, NOT RUN or N/A. Provide an observation or specific reason, plus the exact ordinal Evidence ID from `W001` through `W403`. Leave Repeat empty unless rerun. For a rerun use the final status, a space, a vertical bar and a short explanation, for example `BLOCKED | Narrator unavailable on repeat`. Preserve **every** intermediate observation under the same ID in EVIDENCE.md. A partial case cannot pass. Explain every N/A. Mark blocked or missing work PARTIAL. Distinguish an execution failure from a verified product defect. Keep added investigations separate from the assigned denominator.

Use the [report template](windows/RESULTS-TEMPLATE.md). Check the final CSV with the reviewed [coverage helper](windows/Measure-Coverage.ps1) in submission mode or independently reconcile first and final counts. Compare with [developer results](downloads/Seed-Shifter-R3-Report.md) and [developer evidence](evidence/) only after recording independent observations. Note disagreements. No self-approval, real-funds certification or production recommendation.

Close test profiles before reconnecting. Follow [PUBLISH.md](windows/PUBLISH.md). Add exactly REPORT.md, COVERAGE.csv, EVIDENCE.md and SHA256SUMS in one fresh UTC run folder on **r3-windows-results**. This repository is public. Remove sensitive material and identifying data. Confirm the uploaded paths, commit and SHA-256 values by a fresh GitHub read. Return the exact application, handoff and verified result commit IDs, verified commit URL, commit-pinned report link, three verdicts, coverage gaps and any blockers. If posting is blocked, retain the sanitized reports and identify the exact missing permission.

Return first and final counts by group, remaining blockers by ID, separate findings and decisions on each previously corrected issue, new defects with evidence, publication verification and one independent offline practice verdict per edition. Do not change any application or previous report. Do not approve for real use.

## Supplemental controls outside the 403 rows

Record EX-DETACHED-TEXT and EX-WATCH-VIEWPORT separately. On a disposable rejected batch, check for any connected, visible, accessible, selected or navigable stale record. If probing retained DOM handles, distinguish an instrumented disconnected reference from application UI or an active draft. Do not save the values. On Watch only at 320 × 640 check textarea reachability, scrolling, caret and outline with keyboard and speech. Repeat the B3 Workbench hybrid first-entry denial under quiet and loaded conditions. Record actual time to retirement of each disclosure and a separate ordinary timer control. Report late dispatch even if a repeat passes.
