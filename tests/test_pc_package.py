"""Distribution checks for experimental PC build 1."""

from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from development.fixture import manifest
from development.package import ARCHIVE, OUTPUT, verify
from offline_browser import packaged_files
from verify_baseline import ROOT, verify_baseline


class PcPackageTests(unittest.TestCase):
    def test_exact_inventory_and_manifest(self):
        verify_baseline()
        original = (ROOT / "SHA256SUMS").read_bytes().decode("ascii")
        names = {line.split("  ", 1)[1] for line in original.splitlines()}
        files = dict(packaged_files())
        self.assertEqual(set(files), names | {"SHA256SUMS", "EXPERIMENTAL.txt"})
        self.assertEqual(len(files), len({name.casefold() for name in files}))
        self.assertEqual(files.pop("SHA256SUMS"), manifest(files))
        notices = [name for name in names if name.startswith("Notices/")]
        self.assertEqual(len(notices), 75)
        for name in notices:
            self.assertTrue(files[name] == (ROOT / name).read_bytes(), name)
        self.assertIn(b"index.html", files["EXPERIMENTAL.txt"])

    def test_reject_modified_zip_even_with_matching_checksum(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / ARCHIVE
            data = (OUTPUT / ARCHIVE).read_bytes() + b"unexpected"
            path.write_bytes(data)
            path.with_suffix(".zip.sha256").write_text(
                f"{sha256(data).hexdigest()}  {ARCHIVE}\n", encoding="ascii", newline="\n"
            )
            with self.assertRaisesRegex(ValueError, "ZIP differs"):
                verify(path.parent)
