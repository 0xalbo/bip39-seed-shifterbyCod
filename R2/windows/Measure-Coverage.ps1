# Read-only R2 inventory reconciliation. Windows PowerShell 5.1 or PowerShell 7.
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
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne 'c8e70792be29cd9f07beef0ebdba6096814cdabe063891ad012e206febcdd7b5') {
    throw 'The assignment template changed. Use a separate results CSV.'
}
function Get-Key($Row) { return (@($Row.Case,$Row.Edition,$Row.Surface,$Row.Browser) -join '|') }
function Read-Inventory([string]$FileName) {
    # Import-Csv can silently ignore trailing columns. Require exactly eight
    # single-line fields, including properly quoted text with commas.
    $field = '(?:"(?:[^"]|"")*"|[^",]*)'
    $lineFormat = '^(?:' + $field + ',){7}' + $field + '$'
    foreach ($line in (Get-Content -LiteralPath $FileName -Encoding UTF8)) {
        if ($line -cnotmatch $lineFormat) { throw 'Expected eight single-line CSV fields.' }
    }
    $rows = @(Import-Csv -LiteralPath $FileName -Encoding UTF8)
    if (!$rows.Count -or ($rows[0].PSObject.Properties.Name -join ',') -cne $columns) {
        throw 'Keep the eight CSV columns in the specified order.'
    }
    return $rows
}
function New-Counters {
    return @{'PASS'=0; 'FAIL'=0; 'BLOCKED'=0; 'NOT RUN'=0; 'N/A'=0}
}
$todo = @{}
foreach ($row in (Read-Inventory $source)) { $todo.Add((Get-Key $row), $row) }
$rows = @(Read-Inventory $Coverage)
if ($rows.Count -ne $todo.Count) { throw 'Missing or extra assignments.' }
$first = @{}
$final = @{}
$unrecorded = 0
$repeats = 0
$ids = @{}
foreach ($row in $rows) {
    $key = Get-Key $row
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
        if ($row.Evidence -cnotmatch '^[A-Za-z][A-Za-z0-9._-]*$' -or $ids.ContainsKey($row.Evidence)) {
            throw "Use a unique, simple evidence ID for $key."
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
