"""Build isolated review inputs in memory. No release files are written."""

from hashlib import sha256
import sys

from tests.verify_baseline import ROOT, verify_baseline
from . import focus, guidance, recovery, shares
from .patch import refresh_policy


def fixture() -> dict[str, bytes]:
    verify_baseline()
    paths = [ROOT / "index.html", ROOT / "START-HERE.txt", *(ROOT / "release").glob("*.html")]
    results = {}
    for path in sorted(paths):
        name = path.relative_to(ROOT).as_posix()
        original = path.read_bytes().decode("utf-8")
        candidate = original
        for change in (focus, guidance, recovery, shares):
            candidate = change.apply(name, candidate)
        if name.endswith(".html"):
            candidate = refresh_policy(original, candidate)
        results[name] = candidate.encode("utf-8")
    return results


def manifest(files: dict[str, bytes]) -> bytes:
    return "".join(
        f"{sha256(files[name]).hexdigest()}  {name}\n" for name in sorted(files)
    ).encode("ascii")


if __name__ == "__main__":
    sys.stdout.buffer.write(manifest(fixture()))
