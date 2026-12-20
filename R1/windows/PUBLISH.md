# Publish the independent audit to GitHub

**Destination** · [0xalbo/bip39-seed-shifterbyCod · r1-windows-results](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r1-windows-results/R1/windows/results) · repository ID `1499285542`

The owner requests that the independent Windows auditor publish the sanitized findings to this public repository and return the verified link. Only use the dedicated results branch. The application, handoff, main, originals and earlier reports must remain unchanged. Do not merge, force-push, tag, release, change permissions, message third parties or publish raw evidence.

## A. Prepare offline

Keep a separate working folder with exactly three UTF-8 files. Save only material suitable for permanent public disclosure.

- **REPORT.md** — follow the [report template](RESULTS-TEMPLATE.md). Include the exact candidate and handoff SHAs, ZIP digests, separate decisions on each edition, new findings, PC-01 through PC-07, initial failures, reruns and limitations.
- **COVERAGE.csv** — use the [blank inventory](COVERAGE.csv). Keep every assignment once, including blocked work. Record the first status, short observation or reason, evidence ID and optional repeat outcome. Use plain text. Avoid spreadsheet formula prefixes. Use ordinary CSV quoting for commas and quotation marks.
- **EVIDENCE.md** — map evidence IDs to edition, browser, scenario, procedure, expected and actual results, attempt number and sanitized counts. Give added cases their own IDs. Include the independent comparison method. Preserve initial failures even if subsequent attempts pass.

Inspect every file manually. Omit raw logs, traces, screen captures, browser profiles, input records, wallet material, QR data, keys, addresses, usernames, local paths, private machine information and credentials. For sensitive findings, publish only a safe description of impact and affected areas. Keep further detail private. Never attach the application or upload the test folder.

Run the reviewed, read-only helper from the handoff's R1 folder if permitted. Substitute the actual sanitized CSV location.

```powershell
.\windows\Measure-Coverage.ps1 -Coverage 'D:\AuditOutput\COVERAGE.csv'
```

Check the three totals and reasons manually as well. It checks the assignment list and notes, not the truth of the observations. A partial report is valuable. Label open items PARTIAL, keep original failed runs and state what remains. If the helper cannot run, compare the first four columns and count the statuses independently.

## B. Publish only after closing the app

Clear the app sessions and close the isolated test profiles before reconnecting. Prefer a separate online publishing workstation with only the three sanitized files. Use an existing authenticated GitHub connection with repository **Contents read/write** access. Check the exact repository name, ID and branch first. Use the auditor's privacy-preserving GitHub no-reply commit identity. Never send a token, reveal credentials, relax a policy or use another person's session.

Use a fresh clone in a new local directory. The following PowerShell example uses Git. Replace the example input directory. If using a connector instead, make the equivalent single additive commit to the same branch with the same four paths and verify it remotely.

```powershell
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath 'D:\AuditOutput').Path
$repo = 'https://github.com/0xalbo/bip39-seed-shifterbyCod.git'
$branch = 'r1-windows-results'
$run = [DateTime]::UtcNow.ToString("yyyyMMdd'T'HHmmss'Z'")
$path = "R1/windows/results/$run"
$files = @('REPORT.md','COVERAGE.csv','EVIDENCE.md')
git -c core.autocrlf=false clone --single-branch --branch $branch $repo "publish-$run"
if ($LASTEXITCODE -ne 0) { throw 'Clone failed' }
Set-Location "publish-$run"
if ((git remote get-url origin) -cne $repo -or (git branch --show-current) -cne $branch) { throw 'Wrong destination' }
if ((git status --porcelain) -or (Test-Path -LiteralPath $path)) { throw 'Use a clean checkout and a fresh run ID' }
New-Item -ItemType Directory -Path $path | Out-Null
$lines = foreach ($name in $files) {
    $inputFile = Join-Path $source $name
    if (-not (Test-Path -LiteralPath $inputFile -PathType Leaf)) { throw 'Missing sanitized report file' }
    $target = Join-Path $path $name
    Copy-Item -LiteralPath $inputFile -Destination $target
    (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() + '  ' + $name
}
[System.IO.File]::WriteAllLines((Join-Path (Resolve-Path $path).Path 'SHA256SUMS'), [string[]]$lines, [System.Text.UTF8Encoding]::new($false))
$allowed = @(($files + 'SHA256SUMS') | ForEach-Object { "$path/$_" })
git add -- $allowed
if ($LASTEXITCODE -ne 0) { throw 'Staging failed' }
$staged = @(git diff --cached --name-only)
if ($LASTEXITCODE -ne 0 -or $staged.Count -ne 4 -or (Compare-Object $allowed $staged)) { throw 'Unexpected staged files' }
git diff --cached --name-status
git diff --cached -- $path
```

Review the staged diff for redactions and four additions only. Ensure the configured author and committer metadata are safe for public use. Then continue in the same shell.

```powershell
git commit -m "Publish independent Windows R1 audit $run"
if ($LASTEXITCODE -ne 0) { throw 'Commit failed' }
$commit = git rev-parse HEAD
git push origin "HEAD:refs/heads/$branch"
if ($LASTEXITCODE -ne 0) { throw 'Push failed. Preserve the local report and resolve the blocker without force.' }
git fetch origin $branch
if ($LASTEXITCODE -ne 0) { throw 'Remote verification unavailable' }
git merge-base --is-ancestor $commit FETCH_HEAD
if ($LASTEXITCODE -ne 0) { throw 'The report commit is missing from the results branch' }
git diff --exit-code $commit FETCH_HEAD -- $path
if ($LASTEXITCODE -ne 0) { throw 'Remote report content differs' }
"https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/$commit/$path/REPORT.md"
```

Confirm the four files and SHA-256 values through a fresh GitHub read or clone. Return the verified commit URL, run ID, per-edition decisions and coverage gaps to the requester. The developer can read the report directly on GitHub. If a later run is needed, use a new timestamp and refer to the prior commit.

If authentication or write permission is unavailable, preserve the local sanitized files and manifest, report **publication blocked**, state the missing capability and provide the files to the owner privately. Never describe a local commit as published.
