# Windows handoff for Experimental PC Build 1

## Download and verify

Download [Seed-Shifter-Qwen-Kit.zip](Seed-Shifter-Qwen-Kit.zip?raw=1) using your own authorized GitHub account, or receive the ZIP privately from the owner. There is no need to share passwords, tokens or GitHub access with Qwen. Open PowerShell in the download folder and run the following before extracting.

```powershell
$expected = '5195154b3ecfb039e1a8339cc0000a93756347bc670cb01d7394b9249da294d2'
$actual = (Get-FileHash -Algorithm SHA256 -LiteralPath '.\Seed-Shifter-Qwen-Kit.zip').Hash
if ($actual -ne $expected) { throw 'Wrong review kit. Stop before extraction.' }
$actual
```

Confirm the digest separately with the owner. A matching checksum establishes file identity only. Use **Extract All** to a new, short local path outside cloud sync. Read `START-HERE.txt` yourself. Keep the outer folder outside Qwen's workspace.

## Start the review

1. Use a fresh local Qwen session that can read files. Give it just `01-Blind.zip` and paste `01-PROMPT.txt`. If needed, extract that packet to a separate folder and grant access to that folder alone. Let Qwen write its report separately. Save it before stage 2.
2. Add `02-Developer.zip` and paste `02-PROMPT.txt`. Save the second report before stage 3.
3. Add `03-Auditor.zip` and paste `03-PROMPT.txt`. Keep the historical applications closed. Return only the reports, coverage, reconciliation and sanitized evidence privately.

Use an isolated environment with no existing wallet data, personal browser profile, auto-sync, extensions or connected signing devices. Use only public disposable examples. Never sign, connect hardware, unlock accounts, fund or broadcast. No device is needed. A hosted Qwen client may send private files to a third party. Obtain the owner's authorization before using any hosted service. An ordinary chat may be limited to reading text.

## Record a real Windows startup result

Disconnect from the network. From the extracted first packet, open **build1 → index.html** directly in a clean local browser profile. The root pages of the two later repository snapshots are the original distribution. Record the Windows and browser versions, the exact ZIP digest, and whether local startup worked. Do not relax policies if this is blocked.

Try **Watch only → Load public BIP84 example**, choose two addresses, then **Explore addresses** and **Clear session**. Compare expected and actual behavior and record only the outcome. Do not include account data or screenshots. This is a native local-file check. Keep its result separate from any automated test using intercepted browser pages.

## Optional setup for the automated suites

Only the human operator should prepare the test environment. Use the full scripts after inspecting them. The kit contains code and pinned requirement lists. Python, dependency packages, browser binaries and Qwen are separate. The following is a Windows translation of the Linux test setup. It has not been validated on Windows. Record blocked checks and skips honestly.

For this layout, extract packets into folders named `02-Developer` and `03-Auditor` beside their ZIPs. Keep stage 3 unavailable to the model until its turn. Provision dependencies before starting offline tests, using an approved package source or local wheelhouse. Use separate, clean Python 3.12 environments because the suites pin different dependency versions. Start in the outer kit folder in PowerShell. Stop if any setup command fails.

```powershell
$kit = (Get-Location).Path
$dev = Join-Path $kit '02-Developer\developer'
$aud = Join-Path $kit '03-Auditor\auditor'
$zip = Join-Path $dev 'experimental\Seed-Shifter-2.5.0-PC-experimental.1.zip'
$env:PYTHONUTF8 = '1'
py -3.12 -m venv .venv-dev
$devPy = Join-Path $kit '.venv-dev\Scripts\python.exe'
& $devPy -m pip install -r (Join-Path $dev 'tests\requirements.txt')
& $devPy -m pip check
& $devPy -m playwright install chromium
$env:TEST_CHROMIUM = (& $devPy -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); print(p.chromium.executable_path); p.stop()").Trim()
if (-not (Test-Path -LiteralPath $env:TEST_CHROMIUM -PathType Leaf)) { throw 'Chromium unavailable' }
$env:AUDIT_CHROMIUM = $env:TEST_CHROMIUM
```

The operator can provision the second environment separately without showing the files to the model.

```powershell
py -3.12 -m venv .venv-audit
$audPy = Join-Path $kit '.venv-audit\Scripts\python.exe'
& $audPy -m pip install -r (Join-Path $aud 'audit\tests\review-requirements.txt')
& $audPy -m pip check
```

Disconnect before testing. In the same PowerShell session, stage 2 commands run under `Set-Location $dev` using `& $devPy` in place of `python`. Stage 3 commands run under `Set-Location $aud` using `& $audPy` in place of `python` and `$zip` for the ZIP argument. For example, the respective integrity checks are below. Run each only in its own stage.

```powershell
Set-Location $dev
& $devPy -B -m development.package --check
```

```powershell
Set-Location $aud
& $audPy -B audit\tests\verify_release.py --zip audit\original\Seed-Shifter-2.5.0-PC.zip
& $audPy -B audit\tests\experimental_launcher.py $zip
```

Use the complete lists in the relevant prompts. The snapshots have no Git database. Avoid Git-object modes and cross-platform byte comparisons of console formatting. Never edit reference hashes to force a pass. The historical snapshots and retired experiments are for inspection only. Preserve any errors privately and share only sanitized summaries.
