# Read-only. No archive extraction, app execution, downloads or setting changes.
# Run from a clean, independently verified Git checkout. Tested with PowerShell 7 on Linux.
# Requires PowerShell 5.1 or newer. Native Windows behavior remains to be tested.
[CmdletBinding()]
param([string]$Extracted, [string]$StandaloneRoot)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$appPin = 'd6a7952627cfb04f77aace7cb3b3f03305a71e61049b378218ef11c0f40d5457'
$fixturePin = '922c81aabc4b9660a26d4f241991fc2b54a4cda13feeedf29aa718a422446025'
$packages = [ordered]@{
    'Seed-Shifter-Flexible-Dice-R3-All.zip' = '18d93031b8293e797d63eb1a5d79131f5a497c39881b7848160c5ec0f1d0e728'
    'Seed-Shifter-B2-Classic-R3.zip' = '4484a5e4142712be683686f2d7dc0881455e81f132cc2653a21f7f99791254b6'
    'Seed-Shifter-B3-Lite-R3.zip' = '419cb75519465f1543b760eade0a4e15da344f00ea026b546b4144296166044c'
    'Seed-Shifter-B4-Pro-R3.zip' = 'f83e73f5887a53ef8e24cb4e82156ba63e45b5ac3e6146161bb6367c94a144fa'
}
$edition = [ordered]@{ B2='Classic'; B3='Lite'; B4='Pro' }

# Enumerate before matching manifests. Do not follow reparse points.
function Read-Directory([string]$Folder, [string]$Prefix, $Table, [bool]$SkipRuns) {
    $dir = Get-Item -LiteralPath $Folder -Force
    if (!$dir.PSIsContainer -or $dir.PSProvider.Name -ne 'FileSystem' -or ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Use a regular, local, unsynced folder.'
    }
    foreach ($item in (Get-ChildItem -LiteralPath $Folder -Force)) {
        $path = $Prefix + $item.Name
        if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Unexpected link or reparse point.' }
        if ($item.PSIsContainer) {
            if ($SkipRuns -and $path -ceq 'windows/results') { continue }
            Read-Directory $item.FullName ($path + '/') $Table $SkipRuns
        } else { $Table.Add($path, $item.FullName) }
    }
}
function Test-FileSet([string]$Folder,[string]$Manifest,[string]$Pin,[string]$Label,[bool]$SkipRuns=$false,[string]$Nested='') {
    $paths = @{}
    Read-Directory $Folder '' $paths $SkipRuns
    # The single adjacent ZIP is verified by the combined manifest and package pins.
    if ($Nested) {
        if ($paths.Keys -cnotcontains $Nested) { throw 'Missing adjacent download.' }
        $paths.Remove($Nested)
    }
    if (!$paths.ContainsKey($Manifest) -or ($paths.Keys -cnotcontains $Manifest)) { throw "Missing $Label manifest." }
    $list = $paths[$Manifest]
    if ($Pin -and (Get-FileHash -LiteralPath $list -Algorithm SHA256).Hash -ne $Pin) {
        throw "Wrong $Label manifest."
    }
    $expected = @{}
    $expected.Add($Manifest,(Get-FileHash -LiteralPath $list -Algorithm SHA256).Hash)
    foreach ($line in (Get-Content -LiteralPath $list -Encoding UTF8)) {
        if ($line -cnotmatch '^([a-f0-9]{64})  (.+)$') { throw "Malformed $Label manifest." }
        $hash = $Matches[1]
        $name = $Matches[2]
        if ($name -match '(^/|[:\\]|(^|/)\.\.?(/|$))' -or !$paths.ContainsKey($name)) { throw "Unexpected or missing path in $Label." }
        $expected.Add($name,$hash)
        if ((Get-FileHash -LiteralPath $paths[$name] -Algorithm SHA256).Hash -ne $hash) { throw "File mismatch in $Label." }
    }
    if ($expected.Count -ne $paths.Count -or (Compare-Object @($paths.Keys) @($expected.Keys) -CaseSensitive)) {
        throw "File inventory mismatch in $Label."
    }
    Write-Host ("Checked {0} files plus the {1} manifest." -f ($expected.Count - 1),$Label)
    return $expected
}
function Test-Zip([string]$Name,$Expected) {
    $zipPath = Join-Path (Join-Path $root 'downloads') $Name
    if ((Get-FileHash -LiteralPath $zipPath -Algorithm SHA256).Hash -ne $packages[$Name]) { throw 'Download mismatch.' }
    $archive = [System.IO.Compression.ZipFile]::OpenRead($zipPath)
    try {
        $names = @{}
        foreach ($entry in $archive.Entries) {
            $key = $entry.FullName
            if (!$Expected.ContainsKey($key)) { throw 'Unexpected archive member.' }
            $names.Add($key,$true)
            $stream = $entry.Open()
            try { $hash = (Get-FileHash -InputStream $stream -Algorithm SHA256).Hash }
            finally { $stream.Dispose() }
            if ($hash -ne $Expected[$key]) { throw 'ZIP member hash mismatch.' }
        }
        if ($names.Count -ne $Expected.Count -or (Compare-Object @($names.Keys) @($Expected.Keys) -CaseSensitive)) {
            throw 'ZIP inventory mismatch.'
        }
        Write-Host ("Checked {0} members of {1}." -f $names.Count,$Name)
    } finally { $archive.Dispose() }
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$null = Test-FileSet $root 'SHA256SUMS' '' 'handoff excluding independent results' $true
$null = Test-FileSet (Join-Path $root 'downloads') 'SHA256SUMS.txt' '' 'downloads'
$null = Test-FileSet (Join-Path $root 'evidence') 'SHA256SUMS' '' 'developer evidence'
$null = Test-FileSet (Join-Path $PSScriptRoot 'fixtures') 'SHA256SUMS' $fixturePin 'public fixtures'
$appRoot = Join-Path $root 'Flexible-Dice'
$all = Test-FileSet $appRoot 'SHA256SUMS' $appPin 'application'
Test-Zip 'Seed-Shifter-Flexible-Dice-R3-All.zip' $all
if ($Extracted) { $null = Test-FileSet $Extracted 'SHA256SUMS' $appPin 'fresh combined extraction' }
foreach ($id in $edition.Keys) {
    $short = $edition[$id]
    $name = "Seed-Shifter-$id-$short-R3.zip"
    if ($all["$id/$short.zip"] -ne $packages[$name]) { throw 'Nested package mismatch.' }
    $pin = $all["$id/SHA256SUMS"]
    $member = @{}
    foreach ($file in $all.Keys) {
        if ($file.StartsWith("$id/") -and $file -cne "$id/$short.zip") {
            $member.Add($file.Substring(3),$all[$file])
        }
    }
    Test-Zip $name $member
    $null = Test-FileSet (Join-Path $appRoot $id) 'SHA256SUMS' $pin "$id packaged edition" $false "$short.zip"
    if ($StandaloneRoot) {
        $null = Test-FileSet (Join-Path $StandaloneRoot $id) 'SHA256SUMS' $pin "$id extraction"
    }
}
if (!$Extracted -or !$StandaloneRoot) { Write-Host 'Incomplete extraction check. Supply both -Extracted and -StandaloneRoot.' }
Write-Output 'Byte checks only. Verify the commit independently and test the extracted applications.'
