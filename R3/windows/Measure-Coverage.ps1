# Read-only R3 inventory reconciliation. Windows PowerShell 5.1 or PowerShell 7.
# Use the untouched inventory for assignment identity and a separate CSV for results.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string]$Coverage,
    [switch]$Submission
)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
$columns = 'Case,Edition,Surface,Browser,Status,Observed,Evidence,Repeat'
$statuses = @('PASS','FAIL','BLOCKED','NOT RUN','N/A')
$source = Join-Path $PSScriptRoot 'COVERAGE.csv'
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne '8f4cd7e1b2f8d824187b4a4a9cee4d8967a46e8ef97ee8a1ef03125cbf935fe0') {
    throw 'The assignment template changed. Use a separate results CSV.'
}
function Get-Key($Row) { return (@($Row.Case,$Row.Edition,$Row.Surface,$Row.Browser) -join '|') }
function Read-Inventory([string]$FileName) {
    # Import-Csv can silently ignore trailing columns. Require exactly eight
    # single-line fields, including properly quoted text with commas.
    $field = '(?:"(?:[^"]|"")*"|[^",]*)'
    $lineFormat = '^(?:' + $field + ',){7}' + $field + '$'
    $item = Get-Item -LiteralPath $FileName -Force
    if ($item.PSIsContainer -or $item.PSProvider.Name -ne 'FileSystem' -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Use a regular local CSV file.'
    }
    $utf8 = [Text.UTF8Encoding]::new($false,$true)
    $lines = [IO.File]::ReadAllLines($item.FullName,$utf8)
    if ($lines.Length -ne 404) { throw 'Expected the header and 403 single-line records.' }
    foreach ($line in $lines) {
        if ($line -match '[\x00-\x1F\x7F]' -or $line -cnotmatch $lineFormat) { throw 'Expected eight single-line CSV fields.' }
    }
    $rows = @((($lines -join "`n") + "`n") | ConvertFrom-Csv)
    if (!$rows.Count -or ($rows[0].PSObject.Properties.Name -join ',') -cne $columns) {
        throw 'Keep the eight CSV columns in the specified order.'
    }
    return $rows
}
function New-Counters {
    return @{'PASS'=0; 'FAIL'=0; 'BLOCKED'=0; 'NOT RUN'=0; 'N/A'=0}
}
$todo = @{}
$order = @(Read-Inventory $source)
if ($order.Count -ne 403) { throw 'The R3 assignment template must contain exactly 403 rows.' }
foreach ($row in $order) { $todo.Add((Get-Key $row), $row) }
$rows = @(Read-Inventory $Coverage)
if ($rows.Count -ne $todo.Count) { throw 'Missing or extra assignments.' }
$first = @{}
$final = @{}
$unrecorded = 0
$repeats = 0
$ids = @{}
$index = 0
foreach ($row in $rows) {
    $key = Get-Key $row
    if ($key -cne (Get-Key $order[$index])) { throw 'The assignment order or identity changed.' }
    $index++
    $expectedId = 'W{0:D3}' -f $index
    if (!$todo.ContainsKey($key)) { throw 'Unexpected or repeated assignment.' }
    foreach ($column in 'Case','Edition','Surface','Browser') {
        if ($row.$column -cne $todo[$key].$column) { throw 'Changed assignment fields.' }
    }
    $todo.Remove($key)
    foreach ($column in 'Observed','Evidence','Repeat') {
        $cell = $row.$column
        if ($null -eq $cell -or $cell -match '^\s*[=@+\-]' -or $cell -match '[\x00-\x1F]') {
            throw "Use single-line plain text in all eight cells for $key."
        }
    }
    if ($row.Status -cnotin $statuses) { throw "Invalid first status for $key." }
    $outcome = $row.Status
    if ($row.Status -ceq 'NOT RUN' -and $row.Repeat -and [string]::IsNullOrWhiteSpace($row.Observed)) {
        throw 'Preserve the original unrun reason before recording a repeat.'
    }
    if ($row.Repeat) {
        $pair = $row.Repeat -split ' \| ', 2
        if ($pair.Count -ne 2 -or $pair[0] -cnotin $statuses -or [string]::IsNullOrWhiteSpace($pair[1])) {
            throw "Use STATUS | explanation for a repeat in $key."
        }
        $outcome = $pair[0]
        $repeats++
    }
    if ([string]::IsNullOrWhiteSpace($row.Observed) -or [string]::IsNullOrWhiteSpace($row.Evidence)) {
        $unrecorded++
    }
    if ($row.Evidence) {
        if ($row.Evidence -cne $expectedId -or $ids.ContainsKey($row.Evidence)) {
            throw "Use evidence ID $expectedId for $key."
        }
        $ids.Add($row.Evidence, $true)
    }
    foreach ($group in @('Total',$row.Edition,$row.Browser,('Surface ' + $row.Surface))) {
        if (!$first.ContainsKey($group)) {
            $first[$group] = New-Counters
            $final[$group] = New-Counters
        }
        $first[$group][$row.Status]++
        $final[$group][$outcome]++
    }
}
if ($todo.Count) { throw 'Unaccounted assignments.' }
foreach ($group in ($first.Keys | Sort-Object)) {
    foreach ($round in 'First','Final') {
        if ($round -eq 'First') { $s = $first[$group] } else { $s = $final[$group] }
        Write-Output ('{0} {1} PASS={2} FAIL={3} BLOCKED={4} NOT RUN={5} N/A={6}' -f $group,$round,$s.PASS,$s.FAIL,$s.BLOCKED,$s['NOT RUN'],$s['N/A'])
    }
}
Write-Output ("Assigned " + $rows.Count + ". Repeated $repeats. Missing notes or evidence $unrecorded.")
if ($unrecorded -and $Submission) { throw 'Give a reason and evidence ID for every row, including incomplete work.' }
if ($unrecorded -or $final.Total.BLOCKED -or $final.Total['NOT RUN']) {
    Write-Output 'PARTIAL. Identify every remaining obligation in the report.'
}
Write-Output 'Check the actual evidence, reasons, failures and repeats manually. Counts cannot establish execution.'
