"""Read-only audit kit and optional sanitized submission checks. Standard library."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from collections import Counter
from io import StringIO
import csv
import re
import stat
import sys

HERE = Path(__file__).resolve().parent
APP = HERE.parent
PIN = 'a1f17f0f742f22d217dccc7751a207d75ddf7782487c07ece61aa4e78adbeb2d'
COVER = 'b0bf406e82fbb9471fade776d5b3f22cf2fc6d8b5dc65c3efc60560527342f22'
ZIP = 'downloads/Seed-Shifter-Broadcast.zip'


def require(test, message):
    if not test:
        raise SystemExit('STOP - ' + message)


def readfile(path):
    require(path.is_file() and not path.is_symlink(), 'missing file or link')
    return path.read_bytes()


def digest(data):
    return sha256(data).hexdigest()


def kit():
    manifest = readfile(APP / 'SHA256SUMS')
    require(digest(manifest) == PIN, 'application manifest digest')
    expected = {}
    for line in manifest.decode('ascii').splitlines():
        key, name = line.split('  ', 1)
        data = readfile(APP / name)
        require(digest(data) == key, 'application file mismatch ' + name)
        if name not in (ZIP, '.gitattributes'):
            expected[name] = data
    with ZipFile(APP / ZIP) as archive:
        require(len(archive.infolist()) == len(expected) == 20 and
                set(archive.namelist()) == set(expected), 'ZIP inventory')
        for item in archive.infolist():
            data = expected[item.filename]
            require(not stat.S_ISLNK(item.external_attr >> 16) and
                    item.file_size == len(data) and archive.read(item) == data,
                    'ZIP member mismatch')
    coverage = readfile(HERE / 'COVERAGE.csv')
    require(digest(coverage) == COVER, 'blank broadcaster CSV digest')
    rows = list(csv.reader(StringIO(coverage.decode('utf-8'))))
    require(len(rows) == 73 and all(
        row[0] == f'ETH-{i:03d}' and row[3:] == ['NOT RUN', '', '', '']
        for i, row in enumerate(rows[1:], 1)), 'blank inventory')
    print('Verified 22 manifest entries, 20 identical ZIP members, 72 blank assignments')
    return rows


def submission(folder, blank):
    require(folder.is_dir() and not folder.is_symlink() and
            re.fullmatch(r'[0-9]{8}T[0-9]{6}Z', folder.name), 'UTC run folder name')
    names = ['COVERAGE.csv', 'EVIDENCE.md', 'REPORT.md']
    require(sorted(p.name for p in folder.iterdir()) == names + ['SHA256SUMS'],
            'expected four files')
    data = {name: readfile(folder / name) for name in names}
    sums = ''.join(digest(data[name]) + '  ' + name + '\n' for name in names)
    require(readfile(folder / 'SHA256SUMS') == sums.encode('ascii'),
            'results checksums, name order or LF endings')
    evidence = data['EVIDENCE.md'].decode('utf-8-sig')
    require(data['REPORT.md'].decode('utf-8-sig').strip(), 'empty report')
    rows = list(csv.reader(StringIO(data['COVERAGE.csv'].decode('utf-8-sig')), strict=True))
    require(len(rows) == len(blank) and rows[0] == blank[0], 'CSV count or header')
    first, final = Counter(), Counter()
    allowed = {'PASS', 'FAIL', 'BLOCKED', 'NOT RUN', 'N/A'}
    for row, original in zip(rows[1:], blank[1:]):
        code = original[0]
        require(len(row) == 7 and row[:3] == original[:3], code + ' identity')
        initial, repeat, observation, reference = row[3:]
        require(initial in allowed and (not repeat or repeat in allowed) and
                observation.strip() and reference == code and
                re.search(r'(?m)^## ' + code + r'[ \t]*\r?$', evidence),
                code + ' status or evidence')
        first[initial] += 1
        final[repeat or initial] += 1
    print('First', dict(first), 'Final', dict(final))
    print('Files and references only. Manually review evidence, redaction and verdict.')


if __name__ == '__main__':
    require(len(sys.argv) in (1, 2), 'usage: python verify.py [UTC-run-folder]')
    baseline = kit()
    if len(sys.argv) == 2:
        submission(Path(sys.argv[1]), baseline)
