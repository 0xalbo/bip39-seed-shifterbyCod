# Read-only inventory check. No network access. A complete inventory is not proof of testing.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$Coverage)
Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'
function Get-RowKey($Row) {
    return (@($Row.Case,$Row.Edition,$Row.Surface,$Row.Browser) -join '|')
}
$expected = @(Import-Csv -LiteralPath (Join-Path $PSScriptRoot 'COVERAGE.csv') -Encoding UTF8)
$actual = @(Import-Csv -LiteralPath $Coverage -Encoding UTF8)
if ($expected.Count -ne 301 -or $actual.Count -ne $expected.Count) { throw 'Missing or extra rows. Compare with COVERAGE.csv.' }
$headers = 'Case,Edition,Surface,Browser,Status,Observed,Evidence,Repeat'
if (($actual[0].PSObject.Properties.Name -join ',') -cne $headers) { throw 'Preserve the eight CSV columns and their order.' }
$todo = @{}
foreach ($item in $expected) { $todo.Add((Get-RowKey $item),$item) }
$stats = @{}
foreach ($edition in 'B2','B3','B4') {
    $stats[$edition] = @{'PASS'=0;'FAIL'=0;'BLOCKED'=0;'NOT RUN'=0;'N/A'=0}
}
$missing = 0
$gaps = 0
foreach ($item in $actual) {
    $key = Get-RowKey $item
    if (-not $todo.ContainsKey($key)) { throw 'Unknown or repeated assignment. Compare the first four columns with COVERAGE.csv.' }
    $reference = $todo[$key]
    foreach ($column in 'Case','Edition','Surface','Browser') {
        if ($item.$column -cne $reference.$column) { throw 'Assignment changed. Restore its identifying fields.' }
    }
    $todo.Remove($key)
    if ($item.Status -cnotin @('PASS','FAIL','BLOCKED','NOT RUN','N/A')) { throw 'Unknown status.' }
    $stats[$item.Edition][$item.Status]++
    if ($item.Status -in @('NOT RUN','BLOCKED')) { $gaps++ }
    if ([string]::IsNullOrWhiteSpace($item.Observed) -or [string]::IsNullOrWhiteSpace($item.Evidence)) { $missing++ }
    foreach ($text in @($item.Observed,$item.Evidence,$item.Repeat)) {
        if ($text -match '^\s*[=@+\-]') { throw 'Use plain text cells. Avoid formula prefixes.' }
    }
}
if ($todo.Count -ne 0) { throw 'Unaccounted assignments.' }
foreach ($edition in 'B2','B3','B4') {
    $s = $stats[$edition]
    Write-Output ('{0} PASS={1} FAIL={2} BLOCKED={3} NOT RUN={4} N/A={5}' -f $edition,$s.PASS,$s.FAIL,$s.BLOCKED,$s['NOT RUN'],$s['N/A'])
}
Write-Output ("Assigned rows 301. Unexecuted or blocked $gaps. Missing notes or evidence references $missing.")
if ($gaps -or $missing) { Write-Output 'PARTIAL. Record outstanding work and publish the sanitized status honestly.' }
else { Write-Output 'Inventory accounted for. Review evidence, every N/A, exclusions and failures manually.' }
