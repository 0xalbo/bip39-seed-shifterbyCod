# Rebuild Flexible Dice R3

This reproduces **the distribution from the official R2 ZIP**. It does not establish how the original minified application was compiled. The original development tree, compiler configuration, dependency lock and source-to-release provenance are unavailable. The notice inventory is descriptive. The installed application is static and needs no build tools.

## Inputs and outputs

Use an unmodified full checkout of the verified handoff. The repository ID is 1499285542. The R2 application commit is `839330e935d093db5f196897c529baff2c8e2969`. The builder requires the all-edition ZIP with SHA-256 `9d656a97815ae1042e230f423046155829d7aafbc28654ab80c831e212052e35`. Compare with R3 application `4f197b7e4a10f761404bb6fdd7c198e1f6a76310` using [the manifest](../downloads/SHA256SUMS.txt). The report and test materials are separate handoff files. The four application ZIPs and the complete application directory must match between application and handoff commits.

Review all [builder files](build/) first. Use local CPython with zlib, no optimization, no dependency fetches, a new empty scratch location and no personal data. The commands below run from the repository root. The two builds write into separate previously nonexistent directories. No browser or application code runs. On Windows use a short private path, a clean checkout without line ending conversion and the PowerShell example below.

```sh
set -eu
scratch="$(mktemp -d)"
src=R2/downloads/Seed-Shifter-Flexible-Dice-R2-All.zip
builder=R3/evidence/build
python -I -c 'import sys, zlib; print(sys.version, zlib.ZLIB_RUNTIME_VERSION)'
python -B "$builder/build.py" "$src" "$scratch/one"
python -B "$builder/build.py" "$src" "$scratch/two"
python -B "$builder/verify.py" "$src" "$scratch/one" "$scratch/two" "$scratch/pair" "$scratch/pair.json"
python -B "$builder/verify.py" "$src" R3 "$scratch/one" "$scratch/final" "$scratch/final.json"
cmp "$scratch/pair.json" "$scratch/final.json"
cmp "$scratch/final.json" R3/evidence/results/integrity.json
python -I -B R3/windows/Verify-Archives.py
```

```powershell
$ErrorActionPreference = 'Stop'
$scratch = Join-Path $env:TEMP ('r3-' + [guid]::NewGuid().ToString('N').Substring(0,10))
if (Test-Path -LiteralPath $scratch) { throw 'Fresh directory required' }
$src = 'R2/downloads/Seed-Shifter-Flexible-Dice-R2-All.zip'
py -3 -I -c 'import sys, zlib; print(sys.version, zlib.ZLIB_RUNTIME_VERSION)'
foreach ($id in 'one','two') {
    py -3 -B R3/evidence/build/build.py $src "$scratch/$id"
    if ($LASTEXITCODE -ne 0) { throw 'Build failed' }
}
py -3 -B R3/evidence/build/verify.py $src "$scratch/one" "$scratch/two" "$scratch/pair" "$scratch/pair.json"
if ($LASTEXITCODE -ne 0) { throw 'Pair mismatch' }
py -3 -B R3/evidence/build/verify.py $src R3 "$scratch/one" "$scratch/final" "$scratch/final.json"
if ($LASTEXITCODE -ne 0) { throw 'Published payload mismatch' }
foreach ($id in 'pair','final') {
    if ((Get-FileHash "$scratch/$id.json").Hash -ne (Get-FileHash 'R3/evidence/results/integrity.json').Hash) { throw 'Compare reports' }
}
```

## Exact byte contract

[build.py](build/build.py) checks input and nested manifests and applies count-guarded edits for [rolls](build/digital/patch.py), [focus](build/focus/patch.py) and [styles](build/visual/patch.py). It updates release labels, script and stylesheet CSP digests, file sizes, 252 launcher digest entries and internal manifests. Unchanged files are copied as bytes. Edits use UTF-8 and binary output without OS newline translation.

Every ZIP, including each nested ZIP, uses ASCII member names, forward slashes, ascending case-sensitive path order, DOS timestamp 2026-12-20 00:00:00, creator 3 (Unix), create/extract 2.0, regular files 100644 octal, no directory entries, comments, extra data or flags. Compression uses DEFLATE level 9. The explicit creator fixes a Windows-dependent ZIP default observed on R2. The three standalones each contain 84 entries including one manifest. The 258 combined members include all three exact standalone archives. No development file belongs in an application ZIP.

[verify.py](build/verify.py) checks CRCs, membership, metadata, policy equality after removing only digest values, local references, all 19 titles, launcher pins, unchanged notices, manifests and fresh extracted bytes. See [integrity.json](results/integrity.json) for every path digest and the complete 30-file change list. 228 members are unchanged.

Two clean builds used CPython 3.12.14 (Clang 22.1.3), zlib 1.3.2 on Linux. A third used CPython 3.13.5 (GCC 14.2.0), zlib 1.3.1 on Linux. The unpacked trees and all four ZIP digests agreed. Windows builds are still untested. Different Python ZIP implementations and deflaters can produce different compressed streams. Preserve any discrepancy and compare individual members, uncompressed bytes, nested ZIPs, metadata and compressed streams separately. Never replace the published packages with a local reconstruction.
