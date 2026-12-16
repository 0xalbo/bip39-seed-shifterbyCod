"""Build or verify the standalone experimental PC archive using only Python."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from tests.verify_baseline import ROOT
from .fixture import fixture, manifest


ARCHIVE = "Seed-Shifter-2.5.0-PC-experimental.1.zip"
OUTPUT = ROOT / "experimental"
REVIEW_DIGEST = "45d4b5ea513a756e01ed649c9ad575afe2f0c6e188342a29f19cc676f2f803a9"

FIRST_RUN = """Seed Shifter 2.5.0 PC  |  Experimental build 1
Offline testing with disposable examples only

Never enter real recovery words or private keys. Do not connect a device,
sign, fund or broadcast anything. This unsigned package is for testing.

1. Extract the entire ZIP to a new local folder outside cloud sync.
2. Disconnect from the network. Open index.html in a clean browser profile
   with extensions and sync disabled. Keep the release folder beside it.
3. Choose Watch only, then Load public BIP84 example. Set Address count
   to 2 and choose Explore addresses. You should see two receive addresses.
   Choose Clear session when finished.

No installation, server, Python or account is needed to use the app.
See START-HERE.txt for the offline editions and printed forms.

This package contains the reviewed recovery and interface changes.
The pages retain their original 2.5.0 version labels. The launcher
now warns that the build is unsigned and the hardware tests simulated.
The included SHA256SUMS checks file integrity only. It cannot establish
the publisher's identity. Windows and physical devices remain unverified.
"""


def payload() -> dict[str, bytes]:
    # fixture() first checks the file list against the pinned import
    # and checks every original digest. Never package a directory recursively.
    reviewed = fixture()
    record = (ROOT / "development" / "REVIEW_SHA256SUMS").read_bytes()
    if sha256(record).hexdigest() != REVIEW_DIGEST or manifest(reviewed) != record:
        raise ValueError("Review outputs differ from the pinned experimental build")
    files = dict(reviewed)
    for line in (ROOT / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        if name.startswith("Notices/"):
            data = (ROOT / name).read_bytes()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"Notice changed during build: {name}")
            files[name] = data
    if len(files) != 82:
        raise ValueError("Incomplete PC package")
    files["EXPERIMENTAL.txt"] = FIRST_RUN.encode("ascii")
    files["SHA256SUMS"] = manifest(files)
    return files


def build() -> bytes:
    # Fix ordering, permissions, host, timestamps and storage method. Stored
    # entries avoid depending on the compressor version or the local clock.
    stream = BytesIO()
    with ZipFile(stream, "w", compression=ZIP_STORED) as archive:
        for name, body in sorted(payload().items()):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, body)
    return stream.getvalue()


def verify(directory: Path = OUTPUT) -> bytes:
    """Check exact archive bytes before parsing any downloaded ZIP."""
    actual = (directory / ARCHIVE).read_bytes()
    if actual != build():
        raise ValueError("ZIP differs from the reproducible experimental build")
    if (directory / (ARCHIVE + ".sha256")).read_bytes() != manifest({ARCHIVE: actual}):
        raise ValueError("ZIP checksum file differs")
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT, help="Directory for ZIP and checksum")
    parser.add_argument("--check", action="store_true", help="Verify existing files without writing")
    args = parser.parse_args()
    if not args.check:
        data = build()
        args.output.mkdir(parents=True, exist_ok=True)
        for name, body in ((ARCHIVE, data), (ARCHIVE + ".sha256", manifest({ARCHIVE: data}))):
            path = args.output / name
            if path.exists() and path.read_bytes() == body:
                continue
            with path.open("xb") as output:
                output.write(body)
    data = verify(args.output)
    print(manifest({ARCHIVE: data}).decode("ascii"), end="")


if __name__ == "__main__":
    main()
