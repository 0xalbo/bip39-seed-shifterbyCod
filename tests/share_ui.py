"""Disposable share workflows shared by the A04 regression tests."""

from playwright.sync_api import Error, expect

from offline_browser import CandidateBrowserCase


EDITIONS = ("workbench", "expert")


class ShareUI(CandidateBrowserCase):
    def start(self, edition):
        page = self.open_page(f"release/{edition}.html")
        page.get_by_text("Split backup", exact=True).click()
        return page

    def fill_share(self, field, words):
        # Exclude even generated share text from failure traces.
        try:
            self.page.fill(field, words)
        except Error:
            raise AssertionError("Could not enter disposable share") from None

    def make_shares(self, edition, backup, size):
        page = self.start(edition)
        page.fill("#original", backup)
        page.select_option("#threshold", str(size))
        page.check("#trust")
        page.click("#make")
        shares = []
        for _ in range(size):
            page.click("#showShare")
            shares.append(page.inner_text("#shareWords"))
            self.fill_share("#verifyShare", shares[-1])
            page.click("#nextShare")
        expect(page.get_by_role("heading", name="Transcription complete")).to_be_visible()
        expect(page.locator("#verifyShare, #shareWords")).to_have_count(0)
        return shares
