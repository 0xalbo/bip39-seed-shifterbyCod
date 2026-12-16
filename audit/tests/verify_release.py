"""Check the pinned original, optional user-supplied ZIP and immutable Git revision.
The separately archived experiment is accepted only with all six known delta hashes.
"""

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from zipfile import ZipFile

if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
ROOT = Path(__file__).resolve().parents[2]
BASE = "9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd"
ZIP = "3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458"
SUMS = "fefa6cbd31e3e5505c09e07c3454a0495264e7485acca2e8c421edb182ca184d"
REVIEW = {
    "START-HERE.txt": "d9c02297990a45700404da79fad3b37c20e272de1946c70a7b200328d71414c9",
    "index.html": "3162fe2ce46f6d676066ad2c04ba68476db04ff148bcf0ba70a376c756edc904",
    "release/expert.html": "e2f2e66fc9a75e21150cfb626de9f0ffb915f2957d455dd84b2574260ba87eb0",
    "release/wallet-record.html": "0ed8106dbccd30cd07f21a77bb0adf10ae25648d9ae425501be8740fe43385c6",
    "release/watch-only.html": "8278f973e47069d9d5a6c7697f0a9779d8131480a95f1f19447e5534fb4bcdf6",
    "release/workbench.html": "638a4e8a8829c1f2417496d8148c6d18c22a07370590e8840a818eb2bc47fa72",
}


def digest(b):
    return hashlib.sha256(b).hexdigest()


def chromium():
    binary = shutil.which(os.environ.get("AUDIT_CHROMIUM", "chromium"))
    if not binary:
        raise RuntimeError("Set AUDIT_CHROMIUM to a trusted Chromium executable")
    return binary


def manifest():
    raw = (ROOT / "SHA256SUMS").read_bytes()
    if digest(raw) != SUMS:
        raise ValueError("Unexpected original checksum manifest")
    hashes = {line[66:]: line[:64] for line in raw.decode().splitlines()}
    assert len(hashes) == 82
    return hashes


def checked_root():
    folder = os.environ.get("AUDIT_REVIEW_DIR")
    root = Path(folder).resolve() if folder else ROOT
    hashes = manifest()
    if folder:
        hashes.update(REVIEW)
    for name, expected in hashes.items():
        f = root / name
        if not f.resolve().is_relative_to(root) or digest(f.read_bytes()) != expected:
            raise ValueError(f"Unexpected release file {name}")
    return root


def verify(archive=None, git=False):
    root = checked_root()
    names = manifest()
    experiment = root != ROOT
    if experiment and (archive or git):
        raise ValueError("Verify the original and the historical experiment separately")
    report = {
        "target": "R2.2 historical experiment" if experiment else "2.5.0 PC",
        "verified_files": len(names),
        "manifest_sha256": SUMS,
        "verified_zip": None,
        "verified_commit": None,
    }
    if archive:
        data = archive.read_bytes()
        assert digest(data) == ZIP
        with ZipFile(io.BytesIO(data)) as z:
            assert len(z.namelist()) == 82 and set(z.namelist()) == set(names)
            assert z.testzip() is None
            for n in names:
                assert z.read(n) == (root / n).read_bytes(), n
        report["verified_zip"] = ZIP
        report["zip_bytes"] = len(data)
    if git:

        def read(*cmd):
            return subprocess.check_output(["git", *cmd], cwd=ROOT)

        files = set(read("ls-tree", "-r", "--name-only", BASE).decode().splitlines())
        assert files - set(names) == {
            ".gitignore",
            ".gitattributes",
            "README.md",
            "SHA256SUMS",
        }
        for n in names:
            assert read("show", BASE + ":" + n) == (root / n).read_bytes(), n
        assert digest(read("show", BASE + ":SHA256SUMS")) == SUMS
        report["verified_commit"] = BASE
        report["repository_only"] = sorted(files - set(names))
    report["expanded_bytes"] = sum((root / n).stat().st_size for n in names)
    report["editions"] = {
        n: digest((root / n).read_bytes()) for n in names if n.endswith(".html")
    }
    links = re.findall(r'\bhref="([^"]+)"', (root / "index.html").read_text("utf-8"))
    assert (
        set(links) == {n for n in names if n.startswith("release/")} and len(links) == 5
    )
    report["launcher_links"] = len(links)
    for edition in ["workbench", "expert"]:
        text = (root / "release" / (edition + ".html")).read_text("utf-8")
        words = re.findall(r"abandon\nability\n(?:[a-z]+\n){2045}zoo", text)
        assert len(words) == 3
        assert all(
            digest((x + "\n").encode())
            == "2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda"
            for x in words
        )
        for sep in ('","', " "):
            prefix = sep.join(("academic", "acid", "acne")) + sep
            assert text.count(prefix) == 1
            family = (
                text[text.index(prefix) :]
                .split('"' + ("]" if sep == '","' else "."), 1)[0]
                .split(sep)
            )
            assert len(family) == len(set(family)) == 1024
            assert (
                digest(("\n".join(family) + "\n").encode())
                == "bcc4555340332d169718aed8bf31dd9d5248cb7da6e5d355140ef4f1e601eec3"
            )
    report["verified_slip39_lists"] = 4
    report["verified_english_lists"] = 6
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--zip", type=Path)
    cli.add_argument("--git", action="store_true")
    args = cli.parse_args()
    print(json.dumps(verify(args.zip, args.git), indent=2))
