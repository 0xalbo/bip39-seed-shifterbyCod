# Track B · Ethereum Broadcaster 0.1.0 on Windows

**Simulation only.** The HTML can contact real providers and submit a transfer. Keep the test machine disconnected from external networks. Do not sign or submit anything. Use invented fixtures, mock requests and disposable local profiles. No wallet, private key, seed, real transaction blob, device pairing, RPC provider, block explorer or live network, including Sepolia. Never override a security control to make a case pass.

## Identify and stage

- Public repository [0xalbo/bip39-seed-shifterbyCod](https://github.com/0xalbo/bip39-seed-shifterbyCod), ID **1499285542**, branch `ethereum-broadcaster`. Record the 40-character commit of the [combined prompt](../../WINDOWS-AUDITOR.md) supplied by the user as the handoff. Require the exact pinned prompt commit before execution.
- [Application tree](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/ec1d05efed367ced2d3050f1ef1539b1bde037ea/Ethereum-Broadcaster) at `ec1d05efed367ced2d3050f1ef1539b1bde037ea`.
- [Exact ZIP](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/ec1d05efed367ced2d3050f1ef1539b1bde037ea/Ethereum-Broadcaster/downloads/Seed-Shifter-Broadcast.zip) · SHA-256 `b67e76c2b48879c243a9e25089447abcbe87cafc883418eea424e18036761f22`.
- Standalone HTML · SHA-256 `685fdc504f02c1648cce2fecfaccf4638cc4e2c526eaa9bdfe5a5b28088f929e`.
- [Application SHA256SUMS](../SHA256SUMS) · SHA-256 `a1f17f0f742f22d217dccc7751a207d75ddf7782487c07ece61aa4e78adbeb2d`. Checksums establish byte identity only.

On a clean staging machine, use a short path outside cloud sync. Keep the staging checkout read-only for the audit. Verify identity and access before downloading. In PowerShell replace the placeholder with the full SHA in the pinned prompt URL.

```powershell
$ErrorActionPreference = 'Stop'
$project = '0xalbo/bip39-seed-shifterbyCod'
$info = Invoke-RestMethod "https://api.github.com/repos/$project"
if ($info.id -ne 1499285542 -or $info.full_name -cne $project -or $info.private) { throw 'Wrong project' }
$url = "https://github.com/$project.git"
$app = 'ec1d05efed367ced2d3050f1ef1539b1bde037ea'
$handoff = 'PASTE_FULL_PROMPT_COMMIT_HERE'
if ($handoff -cnotmatch '^[a-f0-9]{40}$') { throw 'Supply the pinned prompt commit' }
git -c core.autocrlf=false clone --single-branch --branch ethereum-broadcaster $url ETH-review
if ($LASTEXITCODE) { throw 'Clone failed' }
Set-Location ETH-review
git config --local core.autocrlf false
if ((git remote get-url origin) -cne $url -or (git rev-parse HEAD) -cne $handoff -or (git rev-parse 'HEAD^') -cne $app -or (git status --porcelain)) { throw 'Check origin, commits and files' }
git diff --exit-code 844d6ba048107c0a997a5b378bcdcd9c1cc4c674 HEAD -- R3 B2 B3 B4
if ($LASTEXITCODE) { throw 'Unexpected application change' }
Get-FileHash Ethereum-Broadcaster/SHA256SUMS,Ethereum-Broadcaster/Seed-Shifter-Broadcast.html,Ethereum-Broadcaster/downloads/Seed-Shifter-Broadcast.zip -Algorithm SHA256
```

Compare each digest above. Read [verify.py](verify.py) first. From the repository root, run `py -3 -I Ethereum-Broadcaster/windows/verify.py` using trusted Python 3.10+ or independently check every entry and the exact 20 ZIP members before extracting. Verify paths, sizes, byte equality, duplicates and links. Stop on a mismatch. Repeat after testing. Record the handoff and application separately.

Review package lock, dependencies, licenses, source, helpers and test scripts as data. Stage trusted Node 24, npm, Python, Windows Brave and Edge, independent reference tools and the pinned Playwright browsers while online. On a separate staging copy of only the reviewed package manifests, populate an isolated Windows npm cache using `npm ci --ignore-scripts --no-audit --no-fund`. Stage matching Playwright 1.63.0 engines from a trusted installation. Verify tools independently. Keep credentials, existing profiles and real data off the test machine.

## Run offline

1. Disconnect external networking at machine or VM level. Confirm the block independently, without contacting any provider. Keep the browser profile clean, extension-free, unsynced and separate from R3. Disable service workers in the harness. Permit only local test files. Intercept network and WebSocket attempts before navigation. Replace fetch with a fail-closed in-memory mock before loading the page. Prove denial using an inert request and prove interception in each test context. Never forward mock calls. If isolation or mocks cannot be established, mark dependent work BLOCKED. Do not exercise actual submission. Built-in **Try example** is the only uninstrumented demonstration.
2. Extract the verified ZIP to a new working folder. Test its original HTML directly through a local file URL. In a second disposable copy use the staged cache, run the following one at a time, and record all exit codes and versions. Keep the first failed attempt. Compare both generated files under dist with those in the ZIP before trusting browser results. Run the engines separately if a failure prevents the others from running.

```powershell
npm ci --offline --ignore-scripts --no-audit --no-fund
npm run build
Get-FileHash ./dist/Seed-Shifter-Broadcast.html,./Seed-Shifter-Broadcast.html,./dist/NOTICES.txt,./NOTICES.txt
npm test
node tests/browser.mjs Chromium WebKit Firefox
```

3. The browser harness targets the rebuilt HTML. It installs a fetch replacement and rejects other routes. WebKit omits browser offline emulation for local file support, so machine isolation is essential. Keep raw test output private. Scripted results supplement hands-on checks in **installed Windows Brave and Edge**. Playwright Chromium alone cannot stand in for either browser. No requirement to test a live provider, CORS or chain inclusion.
4. Work through every row in [COVERAGE.csv](COVERAGE.csv). ETH-001–012 cover source and suites, ETH-013–024 cover mock transport, ETH-025–048 cover Brave and ETH-049–072 cover Edge. The browser rows require the safety setup throughout. Check uncertain outcomes, duplicate activation, stale file and clipboard callbacks, request history after a demo and the difference between a token contract and the beneficiary. Treat these as test questions. Extend the scope for material observations under separate EXTRA IDs.
5. Use independently sourced offline reference implementations for synthetic format comparisons. No signing or key generation. Verify compatibility with B4 Pro R3 from its read-only export logic under `R3/Flexible-Dice/B4/release` and invented fixtures. Record what the tests cannot establish. Keep provider availability, CORS, physical hardware, chain state and funds explicitly untested.
6. Record your independent findings before comparing with [Linux developer evidence](../checks/). The publication rebuild reproduced the HTML and notices. Node passed 71 parser and 67 mock transport tests. Chromium, WebKit and Firefox passed 39 checks each. Firefox stalled before its first check in the restricted environment and completed unchanged in a separate isolated run. These counts are outside the 72 Windows assignments. No native Windows results are implied.
7. Close test profiles while still disconnected. Follow the [results procedure](results/README.md) using sanitized files only. Never update the application or R3 results as part of this track.
