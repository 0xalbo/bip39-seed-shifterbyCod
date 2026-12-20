# Read-only. No archive extraction, app execution, downloads or setting changes.
# Run from a clean, independently verified Git checkout. Windows PowerShell 5.1 or PowerShell 7.
[CmdletBinding()]
param([string]$Extracted, [string]$StandaloneRoot)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$appPin = 'a8a2a4cd5444bfe143cdbb5cfb6468dca96a5cc2de67e62ae0aeb2a3d64da38d'
$fixturePin = '922c81aabc4b9660a26d4f241991fc2b54a4cda13feeedf29aa718a422446025'
$packages = [ordered]@{
    'Seed-Shifter-Flexible-Dice-R2-All.zip' = '9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35'
    'Seed-Shifter-B2-Classic-R2.zip' = '9075269ac0f228efe62248f8868933a2b6ff814ffa2a6e14c316b79bbee591d4'
    'Seed-Shifter-B3-Lite-R2.zip' = '73ef1162d83096cacc3f01a57e26acf6676b59529120270ef66154486e35de75'
    'Seed-Shifter-B4-Pro-R2.zip' = '43974eb6de3cbf7d2e6cbbc826d892b156c7b919758e075b88469462f8cd7a24'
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
function Test-FileSet([string]$Folder,[string]$Manifest,[string]$Pin,[string]$Label,[bool]$SkipRuns=$false) {
    $paths = @{}
    Read-Directory $Folder '' $paths $SkipRuns
    if (!$paths.ContainsKey($Manifest)) { throw "Missing $Label manifest." }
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
Test-Zip 'Seed-Shifter-Flexible-Dice-R2-All.zip' $all
if ($Extracted) { $null = Test-FileSet $Extracted 'SHA256SUMS' $appPin 'fresh combined extraction' }
foreach ($id in $edition.Keys) {
    $short = $edition[$id]
    $name = "Seed-Shifter-$id-$short-R2.zip"
    if ($all["$id/$short.zip"] -ne $packages[$name]) { throw 'Nested package mismatch.' }
    $pin = $all["$id/SHA256SUMS"]
    $member = @{}
    foreach ($file in $all.Keys) {
        if ($file.StartsWith("$id/") -and $file -cne "$id/$short.zip") {
            $member.Add($file.Substring(3),$all[$file])
        }
    }
    Test-Zip $name $member
    if ($StandaloneRoot) {
        $null = Test-FileSet (Join-Path $StandaloneRoot $id) 'SHA256SUMS' $pin "$id extraction"
    }
}
if (!$Extracted -or !$StandaloneRoot) { Write-Host 'Incomplete extraction check. Supply both -Extracted and -StandaloneRoot.' }
Write-Output 'Byte checks only. Verify the commit independently and test the extracted applications.'
