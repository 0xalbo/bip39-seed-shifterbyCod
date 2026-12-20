# Full independent Windows audit · Flexible Dice R2

Audit **B2 Classic R2, B3 Lite R2 and B4 Pro R2** independently. Test all **361** assignments on the exact packages below. Investigate other defects. Return separate verdicts and publish sanitized evidence to the designated public results branch. No previous results count as your observations. This audit is for offline disposable practice only.

Read these instructions and the [complete test inventory](windows/FULL-SCOPE.md), [native Windows procedure](windows/NATIVE-WINDOWS.md), [report template](windows/RESULTS-TEMPLATE.md) and [publication procedure](windows/PUBLISH.md) before acting. The entire audit kit, including the [blank coverage sheet](windows/COVERAGE.csv) and [disposable fixtures](windows/fixtures/), is in this repository.

## 1. Verify identity before downloading

- Public repository [0xalbo/bip39-seed-shifterbyCod](https://github.com/0xalbo/bip39-seed-shifterbyCod) · GitHub repository ID **1499285542**
- [R2 application commit](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/839330e935d093db5f196897c529baff2c8e2969) · `839330e935d093db5f196897c529baff2c8e2969`
- [Handoff](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r2-windows-audit/R2) · `r2-windows-audit`. Record the handoff HEAD separately from the application commit. Use only **R2**. Skip the repository root application, R1, Themes and other projects.
- [Independent results destination](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r2-windows-results/R2/windows/results) · `r2-windows-results`. Only a new sanitized run folder may be added after testing.

| Exact application download | SHA-256 |
|---|---|
| [Seed-Shifter-Flexible-Dice-R2-All.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/839330e935d093db5f196897c529baff2c8e2969/R2/downloads/Seed-Shifter-Flexible-Dice-R2-All.zip) | `9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35` |
| [Seed-Shifter-B2-Classic-R2.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/839330e935d093db5f196897c529baff2c8e2969/R2/downloads/Seed-Shifter-B2-Classic-R2.zip) | `9075269ac0f228efe62248f8868933a2b6ff814ffa2a6e14c316b79bbee591d4` |
| [Seed-Shifter-B3-Lite-R2.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/839330e935d093db5f196897c529baff2c8e2969/R2/downloads/Seed-Shifter-B3-Lite-R2.zip) | `73ef1162d83096cacc3f01a57e26acf6676b59529120270ef66154486e35de75` |
| [Seed-Shifter-B4-Pro-R2.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/839330e935d093db5f196897c529baff2c8e2969/R2/downloads/Seed-Shifter-B4-Pro-R2.zip) | `43974eb6de3cbf7d2e6cbbc826d892b156c7b919758e075b88469462f8cd7a24` |

## 2. Obtain the kit while online

Use a clean, short, local path on a staging machine. Use a fresh folder outside synchronization services. Check repository identity, current handoff and results branches, and posting access. Read files as data. Review helper and application code before execution. Fetch approved independent reference tools and their public fixtures before isolation. Verify provenance separately. Never relax system security policy.

```powershell
$ErrorActionPreference = 'Stop'
$project = '0xalbo/bip39-seed-shifterbyCod'
$info = Invoke-RestMethod "https://api.github.com/repos/$project"
if ($info.id -ne 1499285542 -or $info.full_name -cne $project -or $info.private) { throw 'Project mismatch' }
$repo = "https://github.com/$project.git"
$candidate = '839330e935d093db5f196897c529baff2c8e2969'
git -c core.autocrlf=false clone --single-branch --branch r2-windows-audit $repo R2-review
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location R2-review
if ((git remote get-url origin) -cne $repo -or (git branch --show-current) -cne 'r2-windows-audit') { throw 'Wrong checkout' }
$handoff = git rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or (git status --porcelain)) { throw 'Check the handoff checkout' }
$handoff
git merge-base --is-ancestor $candidate HEAD
if ($LASTEXITCODE -ne 0) { throw 'Missing application commit' }
git diff --exit-code $candidate HEAD -- R2/Flexible-Dice 'R2/downloads/*.zip'
if ($LASTEXITCODE -ne 0) { throw 'Application differs' }
Set-Location R2
```

If Git is unavailable, download the [handoff ZIP](https://github.com/0xalbo/bip39-seed-shifterbyCod/archive/refs/heads/r2-windows-audit.zip) and extract its R2 directory. Record the handoff revision before and after download and compare the inner application ZIPs with the pinned downloads. The outer transport ZIP has a different identity. If the API or branch is unavailable, independently confirm the project ID and commits before proceeding. Missing write access alone does not prevent offline testing.

## 3. Isolate Windows and verify all four applications

Use a dedicated, disposable native Windows system with **physical network disconnection before application execution** and independent monitoring. Never change a shared host. Follow [NATIVE-WINDOWS.md](windows/NATIVE-WINDOWS.md) for preparation, blocked cases, the live Narrator script, display scaling and network evidence. Use installed Brave and Microsoft Edge with fresh local profiles. Run the two browsers separately. No browser synchronization, extensions, cloud clipboard, clipboard history or saved passwords. Leave OS protections enabled. Record actual conditions.

Use only built-in public examples, documented public references and disposable practice inputs. Keep **Wallet Lab, private-key inspection, account unlocking, devices and cameras, transaction preparation, signing and broadcasts** outside runtime testing. Review restricted controls statically only. Never use any real wallet, secret or funds. Mock clipboard writes in isolation, cancel actual copies, intercept test exports in memory and cancel print preview. No physical printing. No external applications or links from the app. Preserve every checkout, package and historical result.

With PowerShell in **R2**, verify the four SHA-256 values before extraction. Use a private, short, unsynced local temporary directory. Ensure adequate space and Windows path length. Keep report files outside both the extraction and checkout.

```powershell
$ErrorActionPreference = 'Stop'
$packages = [ordered]@{
    'Seed-Shifter-Flexible-Dice-R2-All.zip' = '9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35'
    'Seed-Shifter-B2-Classic-R2.zip' = '9075269ac0f228efe62248f8868933a2b6ff814ffa2a6e14c316b79bbee591d4'
    'Seed-Shifter-B3-Lite-R2.zip' = '73ef1162d83096cacc3f01a57e26acf6676b59529120270ef66154486e35de75'
    'Seed-Shifter-B4-Pro-R2.zip' = '43974eb6de3cbf7d2e6cbbc826d892b156c7b919758e075b88469462f8cd7a24'
}
foreach ($name in $packages.Keys) {
    $zip = Join-Path '.\downloads' $name
    if ((Get-FileHash -LiteralPath $zip -Algorithm SHA256).Hash -ne $packages[$name]) { throw 'ZIP hash mismatch' }
}
$work = Join-Path $env:TEMP ('R2-' + [guid]::NewGuid().ToString('N').Substring(0,10))
if (Test-Path -LiteralPath $work) { throw 'Use a fresh folder' }
New-Item -ItemType Directory -Path $work | Out-Null
$all = Join-Path $work 'Practice É 中'
$single = Join-Path $work 'Individual'
Expand-Archive -LiteralPath '.\downloads\Seed-Shifter-Flexible-Dice-R2-All.zip' -DestinationPath $all
foreach ($item in 'B2-Classic','B3-Lite','B4-Pro') {
    $id = $item.Substring(0,2)
    Expand-Archive -LiteralPath ".\downloads\Seed-Shifter-$item-R2.zip" -DestinationPath (Join-Path $single $id)
}
.\windows\VERIFY-R2.ps1 -Extracted $all -StandaloneRoot $single
$all
$single
```

Read [VERIFY-R2.ps1](windows/VERIFY-R2.ps1) first. It checks the handoff tree against [SHA256SUMS](SHA256SUMS) except the independent results directory, checks submanifests, compares all four ZIPs with the expected files, validates nested ZIP identity and checks the fresh extractions. Repeat after testing. Confirm unchanged Git state. If scripts are prohibited, use an independent SHA-256 tool for all the same checks. Check exact member names, no duplicates or unsafe paths, CRCs, and equality of each standalone extraction with the matching combined subfolder except the nested ZIP itself. Compare every entry in the application, downloads, evidence and fixture manifests. Stop on an identity, byte or membership discrepancy and identify the affected file. Matching hashes alone cannot authenticate a publisher.

Open the fresh collection's index.html via **file://**. Exercise all 19 pages. Smoke-test all three standalone index files, every local target, and their public Watch only examples. Use the combined copies for detailed testing after equality is established. Repeat under a simple path and a path with spaces, accented and non-ASCII characters. Record the package used for each observation.

## 4. Run the entire inventory

Use a separate working copy of [COVERAGE.csv](windows/COVERAGE.csv) and apply [FULL-SCOPE.md](windows/FULL-SCOPE.md). The first 301 rows preserve the original assignments. They include 54 PC checks, the six WIN-02 and six NET-01 assignments. The other 60 rows are new. There are 174 Brave rows, 174 Edge rows and 13 static reviews. Each runtime row requires its own observation. Include errors, cancellations, retries, timeouts, interrupted input, rapid switches and stale state within each relevant workflow.

| Edition | Rows | Important differences |
|---|---:|---|
| B2 Classic | 116 | Exact formatting, consecutive reference rows, legacy tools and blank paper guides |
| B3 Lite | 117 | Newer comparisons, nonconsecutive rows where offered, Expert and recovery tools, no Wallet Lab or transaction and device workflows |
| B4 Pro | 128 | Flexible Expert physical and digital dice, separate fixed Workbench, recovery versus replay, guard thresholds and control availability |

For the original Windows findings run the following additional checks in both browsers and both forms. Use fresh disposable sessions for independent variations. Record subcase counts in EVIDENCE.md and preserve failures and retries.

- **R2-SPLIT-01 · ADD-SPLIT-MASK**. All editions, 12 and 24 words. Exercise each original field, individual share, previously revealed share, transcription, read-back, reconstruction input, reconstructed result and expanded sensitive detail. Open QR, dismiss by supported routes and check closure. Inspect the original input, transcription and each recovery share separately after Resume. Reveal only the first recovery share and confirm the second stays covered. Repeat in reverse order. Use Hide now and Resume repeatedly, actual tab switch, minimize and restore, idle hide and Resume, mode changes, dialog exits and navigation. Sensitive values must stay concealed visually and to assistive tools. Controls should require a fresh disclosure. Confirm unfinished work survives intended Hide, deliberately reveal it again, complete reconstruction and independently compare the disposable original. Test Clear from visible and hidden views, Undo, Back, Forward, reload, exit and fresh launch. No stale result should return. Hide provides no password protection or erasure guarantee.
- **R2-ROLL-01 · EX-ROLL-REVIEW**. Use physical and hybrid modes on all forms. With matching `initial-55.txt` entries, begin importing `replacement-55.txt` under a controlled delay of the local file read. Open the second-entry review while the read is pending. Confirm the review is visible, release the read and verify the first entry changed, the second was cleared and the old review closed immediately. Confirm the control is disabled and the old review is absent. If the timing cannot be controlled, record BLOCKED for this portion. Repeat twice per mode per row, **48 observations minimum**. Also test an ordinary replacement started with the review already open. Old text and stale selection must disappear when confirmation clears. A disabled button cannot have an open review. Also test first-entry review, repeated open and close, failed, empty, oversized and repeated valid imports, edits, restart, source, length and conversion changes, Hide, Resume, Clear and 30-second timeout. In isolated automation delay local reads, then try a newer import, manual edit, workflow change, Hide and Clear separately. Resolve reads in both orders. Old reads and timers must never restore obsolete values. Check generation availability with valid confirmation and the correct rejection or warning after invalidation, including the explicitly cautioned B4 single-entry option.
- **R2-REST-01 · ADD-REST** and **R2-REST-CONTROL-01**. Read B2 START-HERE, bundled help, warnings, printed guidance and both launch paths. Compare with B3 and B4 independently. In both forms try successful, failed and corrected rehearsal pairs. Repeat for trusted pairs. After a failed trusted comparison, try rehearsal, a missing reference, a wrong second reference and then a fresh valid trusted pair. Confirm only a trusted match resolves the trusted requirement. Check withheld sensitive controls without opening them, correct malformed input, then edit references after success to verify stale results disappear. Check Classic literal formatting and consecutive references separately.
- **R2-DIGITAL-MASK**. In each digital workflow use one roll and a batch. Note the last face and count privately. Repeat Hide and Resume, a real tab switch and automatic idle Hide. The previous digits and last face must stay concealed visually and to assistive tools until a deliberate action. Append rolls while covered and check that earlier values stay hidden. Use Show digital rolls to confirm the preserved prefix. Check explicit masking, the 30-second timeout, a canceled copy and a fresh reveal, then test Clear from covered and active views, Undo, reload and history. Check fixed Workbench counts separately from flexible B4 Expert.
- **R2-AX-01**. By keyboard open each available full-secret QR confirmation using a public example, including Legacy and Split where supported. Verify focus on a safe, visible, named control after reveal. Close by keyboard including Escape, cancel the warning separately, then test Hide and Resume. When concealment removes the opener, focus should land on an appropriate available control. Check focus never drops to the page body or a hidden target and Narrator does not automatically announce values.

### All seven prior corrections

Test **both Expert and Workbench in all three editions** for PC-01, PC-04, PC-05 and PC-07. PC-02, PC-03 and PC-06 target **B4 Pro Expert in Flexible Dice R2**. Record each browser, edition and form separately. Use the offline public demo or an empty practice session, Bitcoin testnet where offered and the empty test passphrase. Clear between scenarios.

1. **PC-01 · Failed replacement.** In 12-word Create select physical dice. Enter the disposable record from `initial-55.txt` twice and verify generation is available. Select `invalid-face.txt`, then separately `over-limit.txt`. Both previous inputs must survive. Look for an error and disabled generation until Keep current entries, a deliberate edit or a valid replacement. Check each option separately. A valid replacement must clear the second entry. Repeat on hybrid forms where available. Check that a delayed read cannot undo a newer edit or repopulate a cleared session. Mark timing cases untested if you cannot control completion reliably.
2. **PC-02 · Recovery routes.** B4 Expert → Create → physical dice → 24 words → SeedSigner / COLDCARD. Use the 99-roll fixture twice. After generation select **Clear & rehearse recovery**. Compare with **Home → Restore & verify**. Both should offer words, hex, binary and Dice rolls. The shortcut must start empty and leave key inspection unavailable. Confirm normal replay after selecting the original rule. Never mix in device randomness for replay.
3. **PC-03 · Counts.** In the same physical mode leave the first field empty and type three faces into the second. They must remain unconfirmed. Check partial, unequal, equal and whitespace-separated pairs. Only matching nonempty records may be confirmed. A mismatch must block generation. A one-entry option must carry its caution.
4. **PC-04 · UTF-8 import.** Compare `replacement-55.txt` and `one-bom-55.txt`. They must load identical first entries and clear the second. `two-bom-55.txt`, malformed UTF-8, an embedded marker, empty files and out-of-range faces must fail safely. Use the supplied files as-is. Editors can change the byte order mark. Test the displayed limits of 2,048 bytes on fixed forms and 1 MiB on flexible B4 physical input.
5. **PC-05 · Concealment.** Reveal a public Legacy result and its full-secret QR. Dismiss by Escape, Close and Hide now separately. Verify the QR and previously revealed result disappear. Check Hide → Resume during Legacy entry, ordinary Restore, and a revealed generated practice backup with Expert details expanded. Previously visible material must stay concealed until an explicit reveal. Check Clear from active and hidden screens, then Undo, reload and Back/Forward. Separately check idle hide at 10 minutes and clear at 15 without user input. Distinguish concealment from locking or memory erasure.
6. **PC-06 · Short record warning.** In B4 Expert, use the literal SeedSigner / COLDCARD setting, 24 words and the ordered records `literal-98.txt`, `literal-99.txt` and `literal-100.txt`. Test the 99-roll warning on Create and both recovery routes, before and after derivation. Expect a warning at 99, the 100-roll target, rejection of 98 on replay, and no stale warning or old result after switching to 100. Check the 50-roll boundary for 12 words. Do not pad or trim a record to force a match. Use an independent public reference for comparisons where available.
7. **PC-07 · Signed shifts.** In Legacy use public words. Verify an empty shift is required with a linked accessible hint and Reveal disabled. Check `-10` can be typed, displayed and copied as ASCII. Confirm invalid notation is handled explicitly. Test zero, both signs, wraparound, the ±1 trillion boundaries, out-of-range rejection, both numbering conventions and a restore round trip.

### Independent comparisons and new issues

Use independently obtained, versioned reference implementations offline. Suitable examples include mnemonic for all 2,048 English entries, both numeric conventions, words-only lookup, lengths and checksums, embit for public Bitcoin profiles, descriptors and addresses, eth-keys for public Ethereum examples, and an independent QR decoder. Verify complete paths and public outputs in memory. Include leading zeros, binary and hex, passphrase normalization, Watch only, exact paths, known share recovery, Legacy forward and reverse shifts, dice-only replay and every supported conversion length. Compare deterministic results only under identical methods. For randomized examples verify length, checksum and documented rehearsal. State which checks only establish internal consistency. No randomness or hardware equivalence claim.

Review offline data flows, bundled dependencies, local URLs, policy hashes, generated worker code and teardown. Exercise safe failure paths, asynchronous operations, cancellation, keyboard use, navigation, recovery after errors, Clear, Undo and reload. Hunt for additional issues beyond the listed cases. Retain early failures and distinguish a driver issue from a product defect using unchanged inputs and a controlled repeat. The [native procedure](windows/NATIVE-WINDOWS.md) includes harness pitfalls, real-time idle sessions, required dialogs and separate data sheets.

## 5. Reconcile and publish

Keep the first four fields of each row unchanged. Record **Status** for the first attempt using PASS, FAIL, BLOCKED, NOT RUN or N/A. Provide an observation or specific reason, plus a unique Evidence ID such as `W001`. Leave Repeat empty unless rerun. For a rerun use the final status, a space, a vertical bar and a short explanation, for example `BLOCKED | Narrator unavailable on repeat`. Preserve **every** intermediate observation under the same ID in EVIDENCE.md. A partial case cannot pass. Explain every N/A. Mark blocked or missing work PARTIAL. Distinguish an execution failure from a verified product defect. Keep added investigations separate from the assigned denominator.

Use the [report template](windows/RESULTS-TEMPLATE.md). Check the final CSV with the reviewed [coverage helper](windows/Measure-Coverage.ps1) in submission mode or independently reconcile first and final counts. Compare with [developer results](downloads/Seed-Shifter-R2-Report.md) and [developer evidence](evidence/) only after recording independent observations. Note disagreements. No self-approval, real-funds certification or production recommendation.

Close test profiles before reconnecting. Follow [PUBLISH.md](windows/PUBLISH.md). Add exactly REPORT.md, COVERAGE.csv, EVIDENCE.md and SHA256SUMS in one fresh UTC run folder on **r2-windows-results**. This repository is public. Remove sensitive material and identifying data. Confirm the uploaded paths, commit and SHA-256 values by a fresh GitHub read. Return the verified commit URL, commit-pinned report link, three verdicts, coverage gaps and any blockers. If posting is blocked, retain the sanitized reports and identify the exact missing permission.
