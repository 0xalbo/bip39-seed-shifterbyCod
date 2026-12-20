# Publish a sanitized independent R3 audit

**Only authorized destination** · [0xalbo/bip39-seed-shifterbyCod · r3-windows-results](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r3-windows-results/R3/windows/results) · Public GitHub repository ID **1499285542**.

Use one new UTC-stamped folder under `R3/windows/results/YYYYMMDDTHHMMSSZ/` and one additive commit. Preserve previous runs. Do not touch application files, the audit handoff, development, main, any earlier release, permissions or other branches. No merge, force-push, tags, releases, issues or external messages.

## Prepare offline

Start with a private working copy of the three templates or required records. Keep all 403 assignments. The inherited 361 come first. The three R3 groups contribute 12, 18 and 12 respectively. Available statuses are PASS, FAIL, BLOCKED, NOT RUN and N/A. Explain all unresolved cases. Never infer an unobserved pass from another edition, another browser or the developer tests. Keep failed first attempts and interrupted trials even if a repeat succeeds. Reconcile every earlier blocked assignment separately. A new defect outside the assigned scope goes in the report and evidence under its own ID.

Use a separate folder outside the checkout containing only these three UTF-8 files.

- **REPORT.md** follows [RESULTS-TEMPLATE.md](RESULTS-TEMPLATE.md). Give distinct edition decisions, first and final results, new findings and limitations.
- **COVERAGE.csv** preserves the [inventory](COVERAGE.csv). One assignment per line. Keep all eight columns. Use proper CSV quoting, no formula prefixes, embedded line breaks or empty reasons. The first status remains in Status. For a repeat write the final status followed by a space, a vertical bar, a space and a note. Use the original order and enter W001 through W403 in Evidence by position, starting after the header. Keep all case names, including those beginning with R2. Include blocked, unrun and N/A work. Fill Observed with a short account of the first attempt or why it could not run. Keep Repeat empty where there was no repeat. A valid repeat cell could read `BLOCKED | Native observation still unavailable after retry`. Record the full sequence separately in EVIDENCE.md.
- **EVIDENCE.md** maps every ID to browser, edition, form, package, procedure, expectations, actual observations, independent comparison method, counts, test conditions, initial attempt and repeats. Summarize the native sheets. Include new cases beyond the assigned inventory separately. Keep additional sensitive technical detail private.

Inspect every file before staging. No raw evidence, logs, screenshots, inputs, recovery words, share or dice data, QR contents, wallet material, addresses, keys, local paths, user or host identifiers, profiles, browser data, devices, credentials or tokens. Report sensitive findings by impact, affected scenarios and sanitized outcomes. Never publish the working sheets, fixture copies or binaries.

Review [Measure-Coverage.ps1](Measure-Coverage.ps1). Run in the clean handoff R3 folder if allowed. First check the blank template. Expect 403 assigned, 403 NOT RUN at each stage and zero repeats. Then use -Submission on your separate working copy. Both inventories must match the original identities. Expect zero missing notes or IDs in the submission. A report can be partial even when structurally valid.

```powershell
$ErrorActionPreference = 'Stop'
.\windows\Measure-Coverage.ps1 -Coverage .\windows\COVERAGE.csv
$source = (Resolve-Path -LiteralPath (Read-Host 'Folder containing the three sanitized files')).Path
.\windows\Measure-Coverage.ps1 -Coverage (Join-Path $source 'COVERAGE.csv') -Submission
```

Compare the first and final totals and reasons manually as well. If scripts are restricted, reconcile the eight columns, full assignment set and observations independently. Missing verification must be explicit. A PARTIAL report with precise blockers is useful.

## Publish from a separate online workstation

Clear and close every test session before reconnecting. Transfer only the three sanitized files. Use an authorized authenticated connection with existing contents-write permission. Use the independent auditor's own privacy-preserving GitHub no-reply identity. Do not expose tokens or ask for security changes. Use a short path with a clean parent directory in PowerShell. Check existing submissions on the destination branch before proceeding. Stop if another run already covers your work, or the destination has unrelated changes. Keep the full 40-character handoff commit you verified at acquisition. It differs from the application commit. Do not use a moving ref as a substitute. Review every command before running it.

```powershell
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Read-Host 'Folder containing the three approved files')).Path
$project = '0xalbo/bip39-seed-shifterbyCod'
$info = Invoke-RestMethod "https://api.github.com/repos/$project"
if ($info.id -ne 1499285542 -or $info.full_name -cne $project -or $info.private) { throw 'Project mismatch' }
$repo = "https://github.com/$project.git"
$branch = 'r3-windows-results'
$app = '4f197b7e4a10f761404bb6fdd7c198e1f6a76310'
$handoff = (Read-Host 'Full verified R3 handoff commit').Trim()
if ($handoff -cnotmatch '^[0-9a-f]{40}$' -or $handoff -eq $app) { throw 'Use the full, verified handoff hash' }
$run = [DateTime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
$path = "R3/windows/results/$run"
$files = @('REPORT.md','COVERAGE.csv','EVIDENCE.md')
git -c core.autocrlf=false clone --single-branch --branch $branch $repo "publish-$run"
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location "publish-$run"
if ((git remote get-url origin) -cne $repo -or (git branch --show-current) -cne $branch) { throw 'Wrong destination' }
if ((git status --porcelain) -or (Test-Path -LiteralPath $path)) { throw 'Need clean checkout and fresh run ID' }
$base = git rev-parse HEAD
git merge-base --is-ancestor $app $handoff
if ($LASTEXITCODE -ne 0) { throw 'Missing application ancestry' }
git merge-base --is-ancestor $handoff HEAD
if ($LASTEXITCODE -ne 0) { throw 'Unexpected results branch ancestry' }
git diff --exit-code --quiet $handoff HEAD -- . ':(exclude)R3/windows/results/**'
if ($LASTEXITCODE -ne 0) { throw 'Unexpected differences outside the results tree' }
git diff --exit-code --quiet $app $handoff -- R3/Flexible-Dice 'R3/downloads/*.zip'
if ($LASTEXITCODE -ne 0) { throw 'Application bytes changed' }
$older = @(git diff --name-only --diff-filter=DMRTUXB $handoff HEAD)
if ($LASTEXITCODE -ne 0 -or $older.Count -ne 0) { throw 'Historical changes require investigation' }
New-Item -ItemType Directory -Path $path | Out-Null
$lines = foreach ($name in $files) {
    $inputFile = Get-Item -LiteralPath (Join-Path $source $name) -Force
    if ($inputFile.PSIsContainer -or !$inputFile.Length -or ($inputFile.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Use regular files' }
    $target = Join-Path $path $name
    Copy-Item -LiteralPath $inputFile.FullName -Destination $target
    (Get-FileHash -Algorithm SHA256 -LiteralPath $target).Hash.ToLowerInvariant() + '  ' + $name
}
[System.IO.File]::WriteAllLines((Join-Path (Resolve-Path $path).Path 'SHA256SUMS'), [string[]]$lines, [Text.UTF8Encoding]::new($false))
$allowed = @(($files + 'SHA256SUMS') | ForEach-Object { "$path/$_" })
$before = @{}
foreach ($file in $allowed) { $before[$file] = (Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash }
git -c core.autocrlf=false add -- $allowed
if ($LASTEXITCODE -ne 0) { throw 'Could not stage files' }
$staged = @(git diff --cached --name-only --diff-filter=A)
if ($LASTEXITCODE -ne 0 -or $staged.Count -ne 4 -or (Compare-Object $allowed $staged -CaseSensitive)) { throw 'Expected four additions' }
if (@(git diff --cached --name-only).Count -ne 4) { throw 'Unexpected changes' }
git diff --cached --name-status
git diff --cached -- $path
```

Read the actual diff, inspect the four file hashes and check author and committer identity locally. A Git installation configured to rewrite line endings or filter bytes may produce a different staged copy. Use the byte checks below. Stop on any discrepancy. Stop if anything private or unrelated appears. With the same PowerShell session, publish only the reviewed additions and verify a separate GitHub clone.

```powershell
foreach ($file in $allowed) {
    $blob = git hash-object --no-filters -- $file
    if ($LASTEXITCODE -ne 0 -or (git rev-parse ":$file") -cne $blob) { throw 'Staged bytes differ' }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $before[$file]) { throw 'Local bytes changed' }
}
git commit -m "Publish independent Windows R3 audit $run"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed' }
$commit = git rev-parse HEAD
$added = @(git diff --name-only --diff-filter=A $base $commit)
if ($LASTEXITCODE -ne 0 -or (Compare-Object $allowed $added -CaseSensitive) -or @(git diff --name-only $base $commit).Count -ne 4) { throw 'Unexpected commit' }
if ((git rev-parse "HEAD^") -cne $base -or (git status --porcelain)) { throw 'Unexpected parent or dirty checkout' }
foreach ($file in $allowed) {
    $blob = git hash-object --no-filters -- $file
    if ($LASTEXITCODE -ne 0 -or (git rev-parse "HEAD:$file") -cne $blob) { throw 'Committed bytes differ' }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $before[$file]) { throw 'Local bytes changed' }
}
git push origin "HEAD:refs/heads/$branch"
if ($LASTEXITCODE -ne 0) { throw 'Push failed. Preserve the report. Never force a push.' }
Set-Location ..
git -c core.autocrlf=false clone --single-branch --branch $branch $repo "verify-$run"
if ($LASTEXITCODE -ne 0) { throw 'Fresh verification unavailable' }
Set-Location "verify-$run"
git merge-base --is-ancestor $commit HEAD
if ($LASTEXITCODE -ne 0) { throw 'Commit not present on results branch' }
git diff --exit-code $commit HEAD -- $path
if ($LASTEXITCODE -ne 0) { throw 'Remote result folder changed' }
foreach ($file in $allowed) {
    $blob = git hash-object --no-filters -- $file
    if ($LASTEXITCODE -ne 0 -or (git rev-parse "${commit}:$file") -cne $blob) { throw 'Remote blob mismatch' }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $before[$file]) { throw 'Remote bytes differ' }
}
$check = @(Get-Content -LiteralPath "$path/SHA256SUMS" -Encoding UTF8)
if ($check.Count -ne 3) { throw 'Unexpected checksum count' }
foreach ($name in $files) {
    $hash = (Get-FileHash -LiteralPath "$path/$name" -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($check -cnotcontains ($hash + '  ' + $name)) { throw 'Remote checksum mismatch' }
}
"https://github.com/$project/commit/$commit"
"https://github.com/$project/blob/$commit/$path/REPORT.md"
```

In the fresh clone, compare SHA256SUMS against the three remote result files, then check both links on GitHub. Return the verified commit link and commit-pinned report link, run ID, totals, individual verdicts and unresolved checks. A GitHub connector may perform equivalent checks and a single additive commit. Do not publish twice. If credentials, permission or a branch conflict blocks publication, keep the sanitized files, identify the exact blocker and return them privately to the owner. Distinguish an unverified push from a verified upload.
