"""A04 · Share drills with disposable fixtures and blank record checks."""

from io import BytesIO
from itertools import combinations, product

from playwright.sync_api import expect

from share_ui import EDITIONS, ShareUI


PUBLIC_BACKUPS = ("abandon " * 11 + "about", "abandon " * 23 + "art")


class ShareTests(ShareUI):
    def test_blank_size_blocks_only_the_drill(self):
        for edition in EDITIONS:
            with self.subTest(edition=edition):
                page = self.start(edition)
                expect(page.locator("#threshold")).to_have_value("2")
                page.select_option("#threshold", "3")
                page.click("#drill")
                expect(page.locator("#threshold")).to_have_value("")
                page.select_option("#profile", index=1)
                page.click("#combine")
                expect(page.get_by_role("alert")).to_contain_text("Choose the recorded set size")
                expect(page.locator("#words")).to_have_count(0)

    def test_disposable_split_and_all_pair_round_trips(self):
        # Internal round trip only. Independent share imports are a separate check.
        for edition, backup, size in product(EDITIONS, PUBLIC_BACKUPS, (2, 3)):
            shares = self.make_shares(edition, backup, size)
            for first, second in combinations(range(size), 2):
                with self.subTest(
                    edition=edition, length=len(backup.split()), size=size,
                    pair=(first + 1, second + 1),
                ):
                    page = self.start(edition)
                    page.click("#drill")
                    page.select_option("#profile", index=1)
                    self.fill_share("#shareA", shares[first])
                    self.fill_share("#shareB", shares[second])
                    page.click("#combine")
                    expect(page.get_by_role("alert")).to_contain_text("Choose the recorded set size")
                    expect(page.locator("#words")).to_have_count(0)
                    if second == 2:
                        # Member three is incompatible with a two-member record.
                        page.select_option("#threshold", "2")
                        page.click("#combine")
                        expect(page.get_by_role("alert")).to_contain_text("Invalid share")
                        expect(page.locator("#words")).to_have_count(0)
                    page.select_option("#threshold", str(size))
                    page.click("#combine")
                    self.assertTrue(page.input_value("#words") == backup)

    def test_blank_share_record_and_nonconsecutive_paths(self):
        # A03 also requires guidance for a separately recorded second path.
        page = self.open_page("release/wallet-record.html")
        expect(page.locator("aside")).to_contain_text("Do not record any mnemonic")
        expect(page.locator("main")).to_contain_text("check nonconsecutive paths separately")
        expect(page.locator("main")).to_contain_text("Labels cannot authenticate shares")
        self.assertEqual(page.locator(".plan dd").all_text_contents(), [""] * 7)

    def test_share_labels_fit_a4_and_letter(self):
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest("pypdf is needed to inspect simulated print output")
        page = self.open_page("release/wallet-record.html")
        for paper in ("A4", "Letter"):
            with self.subTest(paper=paper):
                pdf = PdfReader(BytesIO(page.pdf(format=paper)))
                self.assertEqual(len(pdf.pages), 1)
                text = " ".join(pdf.pages[0].extract_text().split())
                for label in ("Set label", "Threshold (required)", "Original set size (total)",
                              "Member 1 label", "Member 2 label", "Member 3 label", "Pairs rehearsed"):
                    self.assertIn(label, text)
