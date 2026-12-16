"""Follow the offline launcher's relative links using only public examples."""

from urllib.parse import urldefrag, urljoin

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase
from test_wallet_vectors import RECEIVE


class PackagedLauncherTests(CandidateBrowserCase):
    def follow(self, label, filename):
        page = self.open_page("index.html")
        expect(page.get_by_role("heading", name="Choose an offline edition")).to_be_visible()
        target = f"release/{filename}.html"
        destination = urljoin(page.url, target)
        link = page.get_by_role("link", name=label, exact=True)
        expect(link).to_have_attribute("href", target)
        link.click()
        self.assertEqual(urldefrag(page.url).url, destination)
        return page

    def test_full_editions(self):
        for name in ("Expert", "Workbench"):
            with self.subTest(edition=name):
                page = self.follow(name, name.lower())
                expect(page.locator(".strip .risk")).to_contain_text(name)
                page.get_by_role("button", name="Restore & verify").click()
                expect(page.locator("#inputMode")).to_be_enabled()
                expect(page.locator("#words")).to_be_visible()

    def test_watch_only_example(self):
        page = self.follow("Watch only", "watch-only")
        expect(page.locator(".strip .risk")).to_contain_text("Watch only")
        page.get_by_role("button", name="Load public BIP84 example").click()
        page.get_by_label("Address count").select_option(label="2")
        page.get_by_role("button", name="Explore addresses").click()
        expect(page.locator(".address > strong")).to_have_text(RECEIVE)
        expect(page.locator(".address > code")).to_have_text(["account/0/0", "account/0/1"])

    def test_printable_guides(self):
        page = self.follow("Recovery card", "recovery-card")
        expect(page.get_by_role("heading", name="Recover the intended wallet")).to_be_visible()
        expect(page.get_by_text("For nonconsecutive paths, check each separately.")).to_be_visible()
        page = self.follow("Wallet settings record", "wallet-record")
        expect(page.get_by_role("heading", name="Wallet settings")).to_be_visible()
        expect(page.get_by_role("heading", name="Split backups only")).to_be_visible()
        expect(page.locator(".plan dd")).to_have_count(7)
