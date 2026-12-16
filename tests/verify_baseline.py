"""Check the original 2.5.0 PC files against the developer's pinned import."""

from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
# Import 9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd. This pin detects drift,
# not authenticity. Review the verifier itself before trusting its results.
MANIFEST_SHA256 = "fefa6cbd31e3e5505c09e07c3454a0495264e7485acca2e8c421edb182ca184d"


def _read_file(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes()


def verify_baseline(root: Path = ROOT) -> None:
    """Raise ValueError or OSError if the original package cannot be verified."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Expected a directory: {root}")
    manifest = _read_file(root / "SHA256SUMS")
    # Only interpret paths from the exact original manifest.
    if sha256(manifest).hexdigest() != MANIFEST_SHA256:
        raise ValueError("SHA256SUMS differs from the pinned 2.5.0 manifest")
    files = {}
    for line in manifest.decode("ascii").splitlines():
        digest, name = line.split("  ", 1)
        files[Path(name)] = digest
    if len(files) != 82:
        raise ValueError("Expected 82 distinct release files")

    # Check parents before descendants. The repository root also contains
    # developer and audit files, but the two package trees are closed sets.
    directories = {p for name in files for p in name.parents if p != Path(".")}
    for name in sorted(directories, key=lambda p: len(p.parts)):
        directory = root / name
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"Expected a package directory: {name}")
        for entry in directory.iterdir():
            relative = entry.relative_to(root)
            if relative not in files and relative not in directories:
                raise ValueError(f"Unexpected package entry: {relative}")

    for name, expected in files.items():
        if sha256(_read_file(root / name)).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")


if __name__ == "__main__":
    verify_baseline()
    print("2.5.0 PC baseline matches all 82 files and the pinned manifest.")
