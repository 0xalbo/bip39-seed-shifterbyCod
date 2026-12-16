"""Verify and extract only the pinned Experimental PC Build 1. No builder imports."""

import io
import json
import stat
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from verify_release import ROOT, checked_root, digest, manifest

COMMIT = "96ba0e57d13d3869b6ee3e76fa11233689cbba96"
ZIP_HASH = "95754053366b030360b87d50d77a088dd8adb9a84f1a9927e4374d18661027fc"
PRIOR = "954457eabc338a5e279c6f6552767bf66572c25b5c079b0094d55462315422ae"
NOTE = "912aad0e1130e0d9161df10b404706c8f75c4b588c3f72b50a5c2e1cbed37494"


def unpack(path: Path, root: Path):
    raw = path.read_bytes()
    if digest(raw) != ZIP_HASH or len(raw) != 3516771:
        raise ValueError("Expected exact Experimental PC Build 1")
    assert checked_root() == ROOT
    assert root.is_dir() and not any(root.iterdir())
    previous = (ROOT / "audit/evidence/retest/replay.json").read_bytes()
    assert digest(previous) == PRIOR
    record = json.loads(previous)["runs"][-1]
    changed = record["in_memory_sha256"]
    baseline = manifest()
    assert set(changed) == {p for p in baseline if not p.startswith("Notices/")}
    expected = {**baseline, **changed, "EXPERIMENTAL.txt": NOTE}
    sums = "".join(f"{h}  {p}\n" for p, h in sorted(expected.items())).encode()
    expected["SHA256SUMS"] = digest(sums)
    with ZipFile(io.BytesIO(raw)) as z:
        assert len(z.infolist()) == len(expected) == 84
        assert len({p.casefold() for p in expected}) == 84
        assert set(z.namelist()) == set(expected)
        assert all(
            stat.S_ISREG(m.external_attr >> 16) and not m.flag_bits & 1
            for m in z.infolist()
        )
        assert z.testzip() is None
        z.extractall(root)
    assert {
        p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()
    } == set(expected)
    for name, checksum in expected.items():
        assert digest((root / name).read_bytes()) == checksum
    assert (root / "SHA256SUMS").read_bytes() == sums
    return {p: (root / p).read_bytes() for p in changed}, {
        "package_commit": COMMIT,
        "sha256": ZIP_HASH,
        "bytes": len(raw),
        "verified_files": len(expected),
        "internal_sha256_entries": len(expected) - 1,
        "crc_errors": 0,
        "original_notices": len(baseline) - len(changed),
        "reviewed_inputs": len(changed),
        "compared_with": record["revision"],
        "review_manifest_sha256": record["output_manifest_sha256"],
        "extra_files": ["EXPERIMENTAL.txt", "SHA256SUMS"],
    }


def extracted(path):
    with TemporaryDirectory() as temp:
        return unpack(path, Path(temp))
