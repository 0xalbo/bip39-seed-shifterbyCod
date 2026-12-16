"""Exercise the preflight against disposable copies of the original package."""

import shutil
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from verify_baseline import ROOT, verify_baseline


class ReleaseIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify_baseline()

    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT / "tests")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("index.html", "START-HERE.txt", "SHA256SUMS"):
            shutil.copyfile(ROOT / name, self.root / name)
        for name in ("release", "Notices"):
            shutil.copytree(ROOT / name, self.root / name)

    def test_audit_and_developer_files_are_outside_the_package(self):
        (self.root / "audit").mkdir()
        (self.root / "audit" / "README.md").write_text("progress")
        verify_baseline(self.root)

    def test_changed_artifact(self):
        (self.root / "release" / "expert.html").write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            verify_baseline(self.root)

    def test_changed_file_with_corresponding_manifest_edit(self):
        path = self.root / "index.html"
        manifest = self.root / "SHA256SUMS"
        old = sha256(path.read_bytes()).hexdigest().encode()
        path.write_bytes(b"edited")
        new = sha256(path.read_bytes()).hexdigest().encode()
        manifest.write_bytes(manifest.read_bytes().replace(old, new))
        with self.assertRaisesRegex(ValueError, "pinned"):
            verify_baseline(self.root)

    def test_missing_artifact(self):
        (self.root / "START-HERE.txt").unlink()
        with self.assertRaisesRegex(ValueError, "START-HERE"):
            verify_baseline(self.root)

    def test_added_files_in_both_package_trees(self):
        for name in ("release", "Notices/ethereumjs-common/src"):
            with self.subTest(directory=name):
                extra = self.root / name / "extra.js"
                extra.touch()
                with self.assertRaisesRegex(ValueError, "Unexpected package entry"):
                    verify_baseline(self.root)
                extra.unlink()

    def test_identical_bytes_via_symlink_are_rejected(self):
        for name in ("index.html", "SHA256SUMS", "release"):
            with self.subTest(name=name):
                original = self.root / name
                moved = original.rename(self.root / "moved")
                try:
                    original.symlink_to(moved, target_is_directory=moved.is_dir())
                except (NotImplementedError, OSError) as exc:
                    moved.rename(original)
                    self.skipTest(f"Symlinks unavailable: {exc}")
                with self.assertRaisesRegex(ValueError, "Expected"):
                    verify_baseline(self.root)
                original.unlink()
                moved.rename(original)
