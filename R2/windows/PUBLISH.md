# Publish a sanitized independent R2 audit

**Only authorized destination** · [0xalbo/bip39-seed-shifterbyCod · r2-windows-results](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r2-windows-results/R2/windows/results) · Public GitHub repository ID **1499285542**.

Use one new UTC-stamped folder under `R2/windows/results/YYYYMMDDTHHMMSSZ/` and one additive commit. Preserve previous runs. Do not touch application files, the audit handoff, development, main, any earlier release, permissions or other branches. No merge, force-push, tags, releases, issues or external messages.

## Prepare offline

Use a separate folder outside the checkout containing only these three UTF-8 files.

- **REPORT.md** follows [RESULTS-TEMPLATE.md](RESULTS-TEMPLATE.md). Give distinct edition decisions, first and final results, new findings and limitations.
- **COVERAGE.csv** preserves the [inventory](COVERAGE.csv). One assignment per line. Keep all eight columns. Use proper CSV quoting, no formula prefixes, embedded line breaks or empty reasons. The first status remains in Status. For a repeat write the final status followed by a space, a vertical bar, a space and a note. Give every assignment a unique simple Evidence ID, including blocked, unrun and N/A work.
- **EVIDENCE.md** maps every ID to browser, edition, form, package, procedure, expectations, actual observations, independent comparison method, counts, test conditions, initial attempt and repeats. Summarize the native sheets. Include new cases beyond the assigned inventory separately. Keep additional sensitive technical detail private.

Inspect every file before staging. No raw evidence, logs, screenshots, inputs, recovery words, share or dice data, QR contents, wallet material, addresses, keys, local paths, user or host identifiers, profiles, browser data, devices, credentials or tokens. Report sensitive findings by impact, affected scenarios and sanitized outcomes. Never publish the working sheets, fixture copies or binaries.

Review [Measure-Coverage.ps1](Measure-Coverage.ps1). Run in the clean handoff R2 folder if allowed. The only input is the separate results folder you select.

```powershell
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Read-Host 'Folder containing the three sanitized files')).Path
.\windows\Measure-Coverage.ps1 -Coverage (Join-Path $source 'COVERAGE.csv') -Submission
```

Compare the first and final totals and reasons manually as well. If scripts are restricted, reconcile the eight columns, full assignment set and observations independently. Missing verification must be explicit. A PARTIAL report with precise blockers is useful.

## Publish from a separate online workstation

Clear and close every test session before reconnecting. Transfer only the three sanitized files. Use an authorized authenticated connection with existing contents-write permission. Use the independent auditor's own privacy-preserving GitHub no-reply identity. Do not expose tokens or ask for security changes. Start PowerShell in a clean parent directory. Review every command before running it.

```powershell
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath (Read-Host 'Folder containing the three approved files')).Path
$project = '0xalbo/bip39-seed-shifterbyCod'
$info = Invoke-RestMethod "https://api.github.com/repos/$project"
if ($info.id -ne 1499285542 -or $info.full_name -cne $project -or $info.private) { throw 'Project mismatch' }
$repo = "https://github.com/$project.git"
$branch = 'r2-windows-results'
$run = [DateTime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
$path = "R2/windows/results/$run"
$files = @('REPORT.md','COVERAGE.csv','EVIDENCE.md')
git -c core.autocrlf=false clone --single-branch --branch $branch $repo "publish-$run"
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location "publish-$run"
if ((git remote get-url origin) -cne $repo -or (git branch --show-current) -cne $branch) { throw 'Wrong destination' }
if ((git status --porcelain) -or (Test-Path -LiteralPath $path)) { throw 'Need clean checkout and fresh run ID' }
$base = git rev-parse HEAD
git merge-base --is-ancestor 839330e935d093db5f196897c529baff2c8e2969 HEAD
if ($LASTEXITCODE -ne 0) { throw 'Unexpected results branch ancestry' }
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
git add -- $allowed
if ($LASTEXITCODE -ne 0) { throw 'Could not stage files' }
$staged = @(git diff --cached --name-only --diff-filter=A)
if ($LASTEXITCODE -ne 0 -or $staged.Count -ne 4 -or (Compare-Object $allowed $staged -CaseSensitive)) { throw 'Expected four additions' }
if (@(git diff --cached --name-only).Count -ne 4) { throw 'Unexpected changes' }
git diff --cached --name-status
git diff --cached -- $path
```

Read the actual diff and check author and committer identity locally. Stop if anything private or unrelated appears. With the same PowerShell session, publish only the reviewed additions and verify a separate GitHub clone.

```powershell
git commit -m "Publish independent Windows R2 audit $run"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed' }
$commit = git rev-parse HEAD
$added = @(git diff --name-only --diff-filter=A $base $commit)
if ($LASTEXITCODE -ne 0 -or (Compare-Object $allowed $added -CaseSensitive) -or @(git diff --name-only $base $commit).Count -ne 4) { throw 'Unexpected commit' }
$hashes = @{}
foreach ($file in $allowed) { $hashes[$file] = (Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash }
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
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $hashes[$file]) { throw 'Remote bytes differ' }
}
"https://github.com/$project/commit/$commit"
"https://github.com/$project/blob/$commit/$path/REPORT.md"
```

Check both links on GitHub. Return the verified commit link and commit-pinned report link, run ID, totals, individual verdicts and unresolved checks. A connector may perform equivalent checks and a single additive commit. Do not publish twice. If credentials, permission or a branch conflict blocks publication, keep the sanitized files, identify the exact blocker and return them privately to the owner. Distinguish an unverified push from a verified upload.
