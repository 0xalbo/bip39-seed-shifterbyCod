"""Read-only ZIP checks. Use after verifying the R3 Git revision and hashes.

No app execution, extraction or network calls. Requires Python 3.9+ with zlib.
"""
import hashlib
import io
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'Flexible-Dice'
PUBLIC = ROOT / 'downloads'
EDITION = {'B2': 'Classic', 'B3': 'Lite', 'B4': 'Pro'}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_zip(label, data, pin, expected):
    require(digest(data) == pin, 'Unexpected package hash')
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        require(not z.comment, 'Unexpected archive comment')
        require(z.namelist() == sorted(expected), 'Unexpected order, duplicates or membership')
        require(len(set(x.casefold() for x in z.namelist())) == len(expected), 'Case collision')
        for i in z.infolist():
            name = i.filename
            require(name.isascii() and not any(c in name for c in ':\\')
                    and all(s not in ('', '.', '..') for s in name.split('/')), 'Unsafe path')
            require(i.create_system == 3 and i.external_attr == 0o100644 << 16
                    and i.create_version == i.extract_version == 20
                    and i.date_time == (2026, 12, 20, 0, 0, 0)
                    and i.compress_type == zipfile.ZIP_DEFLATED and i.flag_bits == 0
                    and not i.extra and not i.comment, 'Unexpected ZIP metadata')
            require(z.read(i) == expected[name], 'Payload mismatch')
        require(z.testzip() is None, 'CRC failure')
        print(label, len(expected), 'members, bytes, CRC and metadata match')


def main():
    # Keep pins in one place. The independent auditor must also check the
    # commit and recorded package hashes against the published handoff.
    source = (ROOT / 'windows' / 'VERIFY-R3.ps1').read_text(encoding='utf-8')
    pins = dict(re.findall(r"'(Seed-Shifter-[A-Za-z0-9.-]+\.zip)' = '([a-f0-9]{64})'", source))
    require(len(pins) == 4, 'Missing package pins')
    expected = {p.relative_to(APP).as_posix(): p.read_bytes() for p in APP.rglob('*') if p.is_file()}
    name = 'Seed-Shifter-Flexible-Dice-R3-All.zip'
    data = (PUBLIC / name).read_bytes()
    check_zip(name, data, pins[name], expected)
    with zipfile.ZipFile(io.BytesIO(data)) as combined:
        for edition, title in EDITION.items():
            root = edition + '/'
            member = root + title + '.zip'
            path = f'Seed-Shifter-{edition}-{title}-R3.zip'
            subset = {key[len(root):]: value for key, value in expected.items()
                      if key.startswith(root) and key != member}
            adjacent = combined.read(member)
            standalone = (PUBLIC / path).read_bytes()
            require(standalone == adjacent, 'Standalone and nested ZIP differ')
            check_zip(path, standalone, pins[path], subset)
            check_zip(member, adjacent, pins[path], subset)


if __name__ == '__main__':
    main()
