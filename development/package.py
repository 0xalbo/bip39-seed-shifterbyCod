"""Build or verify the standalone experimental PC archive using only Python."""

import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from tests.verify_baseline import ROOT
from .build2 import FIRST_RUN, application
from .fixture import manifest


ARCHIVE = "Seed-Shifter-2.5.0-PC-experimental.2.zip"
OUTPUT = ROOT / "experimental"
BUILD_DIGEST = "2bdb98762f4c5c534ddd039889bd97758128959dc19bf00fd0acc492520e5945"


def payload() -> dict[str, bytes]:
    # application() verifies the pinned import and the Build 1 outputs.
    # Never package a directory recursively.
    current = application()
    record = (ROOT / "development" / "BUILD2_SHA256SUMS").read_bytes()
    if sha256(record).hexdigest() != BUILD_DIGEST or manifest(current) != record:
        raise ValueError("Application files differ from the pinned Build 2 manifest")
    files = dict(current)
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
