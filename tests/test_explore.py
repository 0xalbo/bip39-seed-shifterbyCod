"""A03/B02. Exercise the shared comparison UI through Explore addresses."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase
from test_wallet_vectors import CHANGE, RECEIVE, WORDS


class ExploreTests(CandidateBrowserCase):
    def test_workbench(self):
        self.exercise("workbench")

    def test_expert(self):
        self.exercise("expert")

    def exercise(self, edition):
        page = self.open_page(f"release/{edition}.html")
        page.locator("#explore").click()
        derive = page.locator("#derive")
        results = page.locator("#derive + div")
        addresses = results.locator(".address > strong")
        summary = results.locator("[data-reference-state]")
        labels = results.locator(".address .comparison")
        actions = results.locator("button, details, a, canvas, img")

        # The public example shares this renderer but has no reference inputs.
        page.get_by_role("button", name="Load public BIP84 example").click()
        page.locator("#count").select_option("2")
        derive.click()
        expect(addresses).to_have_text(RECEIVE)
        expect(results.get_by_role("button", name="Next page")).to_be_enabled()
        expect(summary).to_have_count(0)

        page.locator("#seedMode").click()
        page.locator("#agree").check()
        page.locator("#enter").click()
        expect(addresses).to_have_count(0)
        page.locator("#words").fill(WORDS)
        page.locator("#empty").check()
        page.locator("#count").select_option("2")
        page.locator("details:has(#source) > summary").click()
        source = page.locator("#source")
        source.select_option("trusted")
        first = page.locator("#reference")
        second = page.locator("#reference2")

        def compare(state, expected_labels):
            expect(addresses).to_have_count(0)
            expect(actions).to_have_count(0)
            derive.click()
            expect(summary).to_have_attribute("data-reference-state", state)
            expect(labels).to_have_text(expected_labels, use_inner_text=True)
            expect(addresses).to_have_text(RECEIVE)
            for index in range(2):
                expect(addresses.nth(index)).to_be_visible()
            if state == "pending":
                expect(summary).to_contain_text("An earlier mismatch is unresolved.")
            if state in ("mismatch", "pending"):
                expect(actions).to_have_count(0)
                expect(summary).to_contain_text("Separate checks cannot resolve a failed pair.")
            else:
                expect(results.get_by_role("button", name="Next page")).to_be_enabled()

        first.fill(RECEIVE[0])
        second.fill(CHANGE)
        compare("mismatch", ["Match", "Mismatch"])

        # Dropping references or switching to a rehearsal cannot resolve
        # a mismatch against two trusted addresses.
        second.fill("")
        compare("pending", ["Match", "Unchecked"])
        first.fill("")
        compare("pending", ["Unchecked", "Unchecked"])

        first.fill(RECEIVE[0])
        second.fill(RECEIVE[1])
        source.select_option("practice")
        compare("pending", ["Rehearsal match", "Rehearsal match"])
        source.select_option("trusted")
        compare("matched", ["Match", "Match"])

        first.fill(CHANGE)
        compare("mismatch", ["Mismatch", "Match"])
        first.fill(RECEIVE[0])
        compare("matched", ["Match", "Match"])
