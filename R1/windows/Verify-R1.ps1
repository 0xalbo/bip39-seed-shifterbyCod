# Read-only. Designed for Windows PowerShell 5.1 and PowerShell 7.
[CmdletBinding()]
param([string]$Extracted)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$AppPin = '339c046f20fae592aba3fe39a711d74169f8e8a4ca6ed07e366a8e4febbb8441'
function Test-PinnedFiles {
    param([string]$Folder,[string]$ListName,[string]$Pin,[int]$Count,[string]$Label)
    $manifest = Join-Path $Folder $ListName
    if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) { throw "Missing manifest in $Label" }
    if ((Get-FileHash -LiteralPath $manifest -Algorithm SHA256).Hash -ne $Pin) { throw "Manifest mismatch in $Label" }
    $seen = @{}
    foreach ($line in (Get-Content -LiteralPath $manifest -Encoding UTF8)) {
        if ($line -cnotmatch '^([0-9a-f]{64})  (.+)$') { throw "Invalid manifest line in $Label" }
        $expected = $Matches[1]
        $relative = $Matches[2]
        if (($relative -match '(^/|[:\\]|(^|/)\.\.?(/|$))') -or $seen.ContainsKey($relative)) { throw "Unsafe or duplicate path in $Label" }
        $seen[$relative] = $true
        $item = Join-Path $Folder $relative
        if (-not (Test-Path -LiteralPath $item -PathType Leaf)) { throw "Missing file in $Label - $relative" }
        if ((Get-FileHash -LiteralPath $item -Algorithm SHA256).Hash -ne $expected) { throw "Hash mismatch in $Label - $relative" }
    }
    if ($seen.Count -ne $Count) { throw "Wrong entry count in $Label" }
    if (@(Get-ChildItem -LiteralPath $Folder -Recurse -Force -File).Count -ne ($Count + 1)) { throw "Unexpected files in $Label. Use a clean folder." }
    Write-Output ("PASS {0} - {1} files plus pinned manifest" -f $Label,$Count)
}
Test-PinnedFiles (Join-Path $Root 'downloads') 'SHA256SUMS.txt' '787480a2066cec9d003df30083de343f6b989f01b4041f2c139085c7b60be21e' 8 'Downloads'
Test-PinnedFiles (Join-Path $Root 'Flexible-Dice') 'SHA256SUMS' $AppPin 257 'R1 application'
Test-PinnedFiles (Join-Path $Root 'evidence') 'SHA256SUMS' '673e55772d37ffa8f84af45a0261868d508110ea93a49564dc66b26e57d0fdf7' 99 'Evidence'
Test-PinnedFiles (Join-Path $PSScriptRoot 'fixtures') 'SHA256SUMS' '922c81aabc4b9660a26d4f241991fc2b54a4cda13feeedf29aa718a422446025' 10 'Disposable test fixtures'
if ($Extracted) { Test-PinnedFiles $Extracted 'SHA256SUMS' $AppPin 257 'Extracted Flexible Dice R1' }
Write-Output 'Byte checks passed. Native Windows behavior still needs independent testing.'
