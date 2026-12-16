"""Read a pinned developer Git object, verify PC inputs, build reviewed bytes in memory.

For --package read the exact Build 1 archive without any developer import.
For a clone, review the exact builder and its imports before execution. Use a clean, disposable
Python environment. No worktree files from the developer clone are imported.
"""

import argparse
import base64
import hashlib
import io
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from verify_release import manifest

FIRST = "568ae843d998ecb3bd6c5b94ce07029f07929322"
UPDATED = "c74bc28707675d72cfd0e614925e7b4af6782c02"
EXPECTED = {
    FIRST: "e85243860ff3e21ad2cc79108ce60083726cc954f88207462d8b336a74aa924e",
    UPDATED: "45d4b5ea513a756e01ed649c9ad575afe2f0c6e188342a29f19cc676f2f803a9",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_policy(original, changed):
    """Only the hash tokens may differ. Recalculate them from the rendered bodies."""
    pattern = rb'<meta http-equiv="Content-Security-Policy" content="([^"]+)"'
    (before,) = re.findall(pattern, original)
    (after,) = re.findall(pattern, changed)
    blank = rb"sha256-[A-Za-z0-9+/=]+"
    assert re.sub(blank, b"", before) == re.sub(blank, b"", after)
    for tag, body in re.findall(rb"<(script|style)>(.*?)</\1>", changed, re.S):
        token = base64.b64encode(hashlib.sha256(body).digest())
        assert tag + b"-src 'sha256-" + token + b"'" in after


def candidate():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "target",
        type=Path,
        help="developer clone or, with --package, the exact Build 1 ZIP",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--package", action="store_true", help="test extracted Build 1 bytes only"
    )
    mode.add_argument("--first", action="store_true", help="use the initial fixture")
    options = parser.parse_args()
    revision = FIRST if options.first else UPDATED
    if "tests" in sys.modules or "development" in sys.modules:
        raise RuntimeError("Use a fresh process for each independent check")
    if options.package:
        from experimental_1 import extracted

        pages, info = extracted(options.target)
        assert info["compared_with"] == UPDATED
        assert info["review_manifest_sha256"] == EXPECTED[UPDATED]
        return pages
    git = ["git", "--no-replace-objects", "-C", str(options.target)]
    data = subprocess.check_output(
        git
        + [
            "archive",
            "--format=zip",
            revision,
            "--",
            "Notices",
            "release",
            "index.html",
            "START-HERE.txt",
            "SHA256SUMS",
            "development",
            "tests/__init__.py",
            "tests/verify_baseline.py",
        ]
    )
    with TemporaryDirectory() as temp, ZipFile(io.BytesIO(data)) as archive:
        root = Path(temp)
        archive.extractall(root)
        files = manifest()
        assert all(
            digest((root / name).read_bytes()) == pin for name, pin in files.items()
        )
        sums = (root / "development/REVIEW_SHA256SUMS").read_bytes()
        assert digest(sums) == EXPECTED[revision]
        sys.path.insert(0, temp)
        try:
            from development.fixture import fixture

            pages = fixture()
        finally:
            sys.path.pop(0)
        assert set(pages) == {
            p for p in files if p.endswith(".html") or p == "START-HERE.txt"
        }
        assert len(pages) == 7
        rebuilt = "".join(f"{digest(pages[p])}  {p}\n" for p in sorted(pages)).encode()
        assert rebuilt == sums
        for path, body in pages.items():
            if path.endswith(".html"):
                check_policy((root / path).read_bytes(), body)
    return pages


if __name__ == "__main__":
    for name, contents in sorted(candidate().items()):
        print(f"{digest(contents)}  {name}")
