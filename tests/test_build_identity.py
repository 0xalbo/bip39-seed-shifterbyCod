"""C03 and C04. Compare the preserved first package with the current ZIP."""

from hashlib import sha256
from io import BytesIO
import unittest
from zipfile import ZipFile

from playwright.sync_api import expect

from development.package import ARCHIVE
from offline_browser import CandidateBrowserCase, packaged_files
from verify_baseline import ROOT


BUILD = "Experimental Build 2"
RESTRICTION = "Do not sign or connect devices"
EXAMPLE = "Load public BIP84 example"
OLD_STEPS = ("TRY WALLET LAB", "Choose Ledger, Trezor or Keystone QR",
             "Unlock only on the device", "Choose Scan signature QR")


def plain_text(data):
    return " ".join(data.decode("utf-8").split())


class PackageGuidanceTests(unittest.TestCase):
    def test_build_one_conflict_and_duplicate_badge(self):
        path = ROOT / "experimental" / "Seed-Shifter-2.5.0-PC-experimental.1.zip"
        data = path.read_bytes()
        self.assertEqual(sha256(data).hexdigest(),
                         "95754053366b030360b87d50d77a088dd8adb9a84f1a9927e4374d18661027fc")
        with ZipFile(BytesIO(data)) as first:
            note = plain_text(first.read("EXPERIMENTAL.txt"))
            self.assertIn("Do not connect a device, sign", note)
            self.assertIn("START-HERE.txt", note)
            guide = plain_text(first.read("START-HERE.txt"))
            for step in OLD_STEPS:
                self.assertIn(step, guide)
            launcher = first.read("index.html")
            self.assertIn(b"Sign on Sepolia only", launcher)
            original = (ROOT / "index.html").read_bytes()
            for badge in (b'class="version">v2.5.0</span>', b'class="flag">Experimental</span>'):
                self.assertIn(badge, original)
                self.assertIn(badge, launcher)
            self.assertNotIn(BUILD.encode(), launcher)

    def test_new_package_and_both_guides_agree(self):
        self.assertEqual(ARCHIVE, "Seed-Shifter-2.5.0-PC-experimental.2.zip")
        for filename in ("EXPERIMENTAL.txt", "START-HERE.txt"):
            with self.subTest(filename=filename):
                guide = plain_text(packaged_files()[filename])
                for phrase in (BUILD, RESTRICTION, "Watch only", EXAMPLE):
                    self.assertIn(phrase, guide)
                for step in OLD_STEPS:
                    self.assertNotIn(step.casefold(), guide.casefold())


class BuildEntryTests(CandidateBrowserCase):
    def test_direct_entry_identity_and_scope(self):
        # Open every page independently, without relying on launcher warnings.
        for width in (320, 1280):
            self.page.set_viewport_size({"width": width, "height": 800})
            for path in ("index.html", "release/workbench.html", "release/expert.html",
                         "release/watch-only.html"):
                with self.subTest(width=width, path=path):
                    page = self.open_page(path)
                    body = page.locator("body")
                    badge = page.locator(".flag" if path == "index.html" else ".strip .risk")
                    expect(badge).to_contain_text(BUILD)
                    expect(badge).to_be_in_viewport(ratio=1)
                    for phrase in (BUILD, RESTRICTION, "Watch only"):
                        expect(body).to_contain_text(phrase, use_inner_text=True)
                    self.assertIn(BUILD, page.title())
                    self.assertNotIn("Sign on Sepolia only", body.inner_text())
                    if path == "index.html":
                        expect(body).to_contain_text(EXAMPLE, use_inner_text=True)
                    elif path != "release/watch-only.html":
                        tile = page.locator("#walletLab")
                        expect(tile).to_contain_text("Outside this exercise")
                        expect(tile).not_to_contain_text("Sign a Sepolia")
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), width)
