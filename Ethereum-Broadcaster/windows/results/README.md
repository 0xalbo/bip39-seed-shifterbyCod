# Independent broadcaster results · publication procedure

This directory starts empty of verdicts. The only authorized publication destination for this review is **ethereum-broadcaster-windows-results** in public repository **0xalbo/bip39-seed-shifterbyCod** (ID **1499285542**). Check the existing runs for the same pinned application before starting. Preserve all previous reports. Use a new UTC folder, one additive commit and only four sanitized files. R3 uses its own [publication procedure](../../../R3/windows/PUBLISH.md).

## Prepare outside the checkout while offline

Create a fresh directory named for the UTC start, for example `YYYYMMDDTHHMMSSZ` with digits in the date and time positions. Use the following contents.

- **REPORT.md** — Record application and handoff SHAs, ZIP, HTML and rebuild hashes, environment versions, isolation controls, first and final counts by target and overall, blocked IDs, regressions, independent findings and uncertainties. For each finding give severity, user impact, expected and actual behavior, minimal safe reproduction, affected versions, evidence ID and retest advice. State the separate suitability verdict for simulation only and the limits of that verdict. Mark incomplete work PARTIAL. No real-funds approval.
- **COVERAGE.csv** — Copy [the blank sheet](../COVERAGE.csv). Preserve header, order and first three fields exactly. Complete all 72 assignments. First is the initial outcome. Repeat is empty unless rerun and then holds the last outcome. Use PASS, FAIL, BLOCKED, NOT RUN or N/A. Record a concise Observation even for blocked or inapplicable cases. Set Evidence to the corresponding ETH-001 through ETH-072. Partial evidence cannot pass.
- **EVIDENCE.md** — Use a Markdown heading like `## ETH-001` on its own line for every ID. Describe method, observations, all repeats and limitations. Include unexpected early failures even when a rerun succeeds. Track additions separately under EXTRA IDs. Identify any harness or environment problem independently from an application defect.
- **SHA256SUMS** — Lowercase SHA-256, two spaces, basename and LF, sorted alphabetically over the other three files. No BOM. Generate after redaction.

Do not publish raw bytes, addresses, transaction hashes, screenshots of inputs, clipboard contents, machine identifiers, usernames, personal paths, access tokens, credentials, logs, profile contents or raw traces. Use synthetic case identifiers, counts, comparisons and public software hashes. Inspect all output manually for privacy. Close profiles and keep raw material offline. Transfer only the four reviewed files to a separate publishing workspace.

From the root of the verified handoff, set `$folder` to the absolute path of your sanitized UTC directory. Read the helper before use.

```powershell
$ErrorActionPreference = 'Stop'
$names = @('COVERAGE.csv','EVIDENCE.md','REPORT.md')
$lines = foreach ($name in $names) {
    $hash = (Get-FileHash -LiteralPath (Join-Path $folder $name) -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $name"
}
[IO.File]::WriteAllText((Join-Path $folder 'SHA256SUMS'), ($lines -join "`n") + "`n", [Text.UTF8Encoding]::new($false))
py -3 -I Ethereum-Broadcaster/windows/verify.py $folder
if ($LASTEXITCODE) { throw 'Check the report files' }
```

## Publish once from a separate clean workspace

Verify the repository ID, full name, public visibility, clean origin and branch again. Use a fresh clone with line-ending conversion off. Use an authorized GitHub no-reply identity and check the staged files manually before committing. The results branch must descend from the exact supplied handoff. If another auditor has already published this run, stop and link it. Never force, merge, change permissions, create releases or overwrite a report.

```powershell
$ErrorActionPreference = 'Stop'
$project = '0xalbo/bip39-seed-shifterbyCod'
$info = Invoke-RestMethod "https://api.github.com/repos/$project"
if ($info.id -ne 1499285542 -or $info.full_name -cne $project -or $info.private) { throw 'Wrong project' }
$url = "https://github.com/$project.git"
$branch = 'ethereum-broadcaster-windows-results'
$run = Split-Path $folder -Leaf
if ($run -cnotmatch '^[0-9]{8}T[0-9]{6}Z$' -or $handoff -cnotmatch '^[0-9a-f]{40}$') { throw 'Supply the UTC directory and pinned handoff SHA' }
$dst = "Ethereum-Broadcaster/windows/results/$run"
git -c core.autocrlf=false clone --single-branch --branch $branch $url ETH-publication
if ($LASTEXITCODE) { throw 'Clone failed' }
Set-Location ETH-publication
git config --local core.autocrlf false
if ((git remote get-url origin) -cne $url -or (git branch --show-current) -cne $branch -or (git status --porcelain) -or (Test-Path $dst)) { throw 'Inspect destination' }
git merge-base --is-ancestor $handoff HEAD
if ($LASTEXITCODE) { throw 'Wrong base' }
New-Item -ItemType Directory -Path $dst -ErrorAction Stop | Out-Null
$names = @('COVERAGE.csv','EVIDENCE.md','REPORT.md','SHA256SUMS')
foreach ($name in $names) { Copy-Item -LiteralPath (Join-Path $folder $name) -Destination $dst }
py -3 -I Ethereum-Broadcaster/windows/verify.py $dst
if ($LASTEXITCODE) { throw 'Invalid results' }
git add -- $dst
if ($LASTEXITCODE) { throw 'Staging failed' }
$expected = $names | ForEach-Object { "A`t$dst/$_" }
$actual = git diff --cached --name-status
if ($LASTEXITCODE -or (Compare-Object $expected $actual -CaseSensitive)) { throw 'Unexpected staged paths' }
git diff --cached
```

After checking redaction, exact paths, worktree and no-reply identity, commit once and verify a fresh read. If a push is rejected, inspect the remote for concurrent work. Preserve the local sanitized folder and state the exact blocker. Never force-push.

```powershell
git commit -m "Publish independent Windows broadcaster audit $run"
if ($LASTEXITCODE) { throw 'Commit failed' }
$commit = git rev-parse HEAD
git push origin "HEAD:refs/heads/$branch"
if ($LASTEXITCODE) { throw 'Publication blocked' }
git -c core.autocrlf=false clone --single-branch --branch $branch $url ../ETH-readback
if ($LASTEXITCODE -or (git -C ../ETH-readback rev-parse HEAD) -cne $commit) { throw 'Verify remote commit' }
foreach ($name in $names) {
    if ((Get-FileHash "../ETH-readback/$dst/$name").Hash -cne (Get-FileHash (Join-Path $folder $name)).Hash) { throw 'Remote file mismatch' }
}
Write-Output "https://github.com/$project/commit/$commit"
Write-Output "https://github.com/$project/blob/$commit/$dst/REPORT.md"
```

Return these links, both pinned inputs, artifact digests, first and final totals, findings and limitations. If verification failed, describe the last confirmed step and retain the sanitized run locally.
