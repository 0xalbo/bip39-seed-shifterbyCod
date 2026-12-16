"""Watch only regression tests using the public BIP84 account-zero example."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase, OfflineBrowserCase


class WatchOnlyCases:
    def test_receive_change_and_clear(self):
        page = self.open_page("release/watch-only.html")
        page.get_by_role("button", name="Load public BIP84 example").click()
        count = page.get_by_label("Address count")
        branch = page.get_by_label("Branch")
        explore = page.get_by_role("button", name="Explore addresses")
        rows = page.locator(".address")

        # Published vectors at https://bips.dev/84/#test-vectors
        # The bare account key only establishes paths relative to that account.
        count.select_option(label="2")
        explore.click()
        expect(rows.locator(":scope > code")).to_have_text(["account/0/0", "account/0/1"])
        expect(rows.locator("strong")).to_have_text([
            "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
            "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g",
        ])

        branch.select_option(label="Change")
        expect(rows).to_have_count(0)
        count.select_option(label="1")
        explore.click()
        expect(rows.locator(":scope > code")).to_have_text(["account/1/0"])
        expect(rows.locator("strong")).to_have_text([
            "bc1q8c6fshw2dlwun7ekn9qwf37cu2rn755upcp6el",
        ])

        page.get_by_role("button", name="Clear session").click()
        expect(page.get_by_label("Account xpub")).to_have_value("")
        expect(rows).to_have_count(0)
        expect(branch).to_have_value("0")
        expect(count).to_have_value("5")

    def test_mainnet_example_rejected_on_testnet(self):
        page = self.open_page("release/watch-only.html")
        page.get_by_role("button", name="Load public BIP84 example").click()
        page.get_by_label("Network").select_option(label="Testnet")
        page.get_by_role("button", name="Explore addresses").click()
        expect(page.get_by_role("alert")).to_contain_text("different network")
        expect(page.locator(".address")).to_have_count(0)


class WatchOnlyTests(WatchOnlyCases, OfflineBrowserCase):
    pass


class CandidateWatchOnly(WatchOnlyCases, CandidateBrowserCase):
    pass
