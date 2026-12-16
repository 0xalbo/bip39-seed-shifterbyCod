"""Review the warnings at the decision points with public UI markers only."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase


FULL = ("expert", "workbench")
ALL = (*FULL, "watch-only")
MARKER = "public marker"


class GuidanceTests(CandidateBrowserCase):
    def test_unsigned_warning_and_hardware_limits(self):
        page = self.open_page("index.html")
        warning = page.locator(".warning")
        expect(warning).to_contain_text("unsigned")
        expect(warning).to_contain_text("checksum cannot identify the publisher")
        expect(page.locator("#signing")).to_contain_text("simulations only")

        for edition in FULL:
            with self.subTest(edition=edition):
                self.open_page(f"release/{edition}.html")
                expect(page.locator("#walletLab")).to_contain_text("Outside this exercise")
                page.locator("#walletLab").click()
                expect(page.locator("main")).to_contain_text("Do not sign or connect devices")
                expect(page.locator("main")).not_to_contain_text("sign the example")
                heading = page.get_by_role("heading", name="Sepolia · Outside this exercise")
                expect(heading).to_contain_text("Hardware tests used simulations only")
                expect(page.locator("#method-ledger")).to_be_visible()

        for menu in ("#openAssets", "#mewMode"):
            with self.subTest(menu=menu):
                self.open_page("release/expert.html")
                expect(page.locator("#walletLab")).to_contain_text("simulations only")
                page.locator("#walletLab").click()
                page.locator(menu).click()
                text = page.locator("main").inner_text()
                self.assertIn("Do not sign or connect devices", text)
                self.assertIn("tests used simulations only", text)
                self.assertLess(text.index("compatibility is unverified"), text.upper().index("WEBHID"))

    def test_passphrase_guidance_survives_edits(self):
        for edition in FULL:
            with self.subTest(edition=edition):
                page = self.open_page(f"release/{edition}.html")
                page.locator("#walletLab").click()
                page.locator("#method-words").click()
                main = page.locator("main")
                for value in (None, "test", "test ", "ＴＥＳＴ", "test"):
                    if value is not None:
                        page.locator("#passphrase").fill(value)
                    expect(main).to_contain_text("Unicode NFKD normalization")
                    expect(main).to_contain_text("Equivalent spellings can open the same wallet")
                    expect(main).not_to_contain_text("Every passphrase selects a different wallet")
                    if value in ("test ", "ＴＥＳＴ"):
                        expect(main).to_contain_text("Spacing, normalization or invisible characters")

    def prepare_marker(self, edition):
        page = self.open_page(f"release/{edition}.html")
        if edition != "watch-only":
            page.locator("#restore").click()
        field = page.locator("#xpub" if edition == "watch-only" else "#reference")
        field.fill(MARKER)
        return field

    def assert_marker_cleared(self):
        values = self.page.locator("input, textarea").evaluate_all("els => els.map(el => el.value)")
        self.assertNotIn(MARKER, values)

    def test_mask_resume_and_clear(self):
        page = self.page
        page.set_viewport_size({"width": 320, "height": 800})
        for edition in ALL:
            with self.subTest(edition=edition):
                field = self.prepare_marker(edition)
                expect(page.locator(".strip .risk")).to_contain_text("Unsigned")
                expect(page.locator(".strip .risk")).to_contain_text("Anyone can resume")
                self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), 320)
                page.locator("#hide").click()
                expect(field).to_be_hidden()
                dialog = page.get_by_role("dialog", name="Screen hidden")
                expect(dialog).to_contain_text("resume without a password")
                expect(dialog).to_contain_text("Clear session before leaving")
                dialog.get_by_role("button", name="Resume").click()
                expect(field).to_have_value(MARKER)
                page.locator("#clear").click()
                self.assert_marker_cleared()

    def test_manual_hiding_exits_lab(self):
        for edition in FULL:
            page = self.open_page(f"release/{edition}.html")
            for action in ("Hide now", "Escape"):
                with self.subTest(edition=edition, action=action):
                    page.locator("#walletLab").click()
                    expect(page.locator(".strip .risk")).to_contain_text("Hide now exits Wallet Lab")
                    expect(page.locator("#leaveLab")).to_be_visible()
                    if action == "Hide now":
                        page.locator("#hide").click()
                    else:
                        page.keyboard.press("Escape")
                    page.get_by_role("button", name="Resume").click()
                    expect(page.locator("#walletLab")).to_be_visible()
                    expect(page.locator("#leaveLab")).to_have_count(0)

    def test_simulated_tab_switch_restores_ordinary_input(self):
        # Exercise the event handler. Headless pages cannot establish OS-level
        # focus transitions, camera shutdown, or the behavior of real devices.
        page = self.page
        for edition in ALL:
            with self.subTest(edition=edition):
                field = self.prepare_marker(edition)
                page.evaluate("""() => {
                    Object.defineProperty(document, 'hidden', {configurable: true, value: true});
                    document.dispatchEvent(new Event('visibilitychange'));
                }""")
                expect(field).to_be_hidden()
                page.evaluate("""() => {
                    delete document.hidden;
                    document.dispatchEvent(new Event('visibilitychange'));
                }""")
                expect(field).to_be_visible()
                expect(field).to_have_value(MARKER)
                expect(page.get_by_role("dialog", name="Screen hidden")).to_have_count(0)

    def test_virtual_idle_mask_and_expiry(self):
        page = self.page
        page.clock.install()
        for edition in ALL:
            with self.subTest(edition=edition):
                field = self.prepare_marker(edition)
                page.clock.fast_forward(590_000)
                expect(field).to_be_visible()
                page.clock.fast_forward(15_000)
                expect(field).to_be_hidden()
                expect(page.get_by_role("dialog", name="Screen hidden")).to_be_visible()
                page.clock.fast_forward(300_000)
                expect(page.get_by_text("Session expired", exact=False)).to_be_visible()
                self.assert_marker_cleared()
