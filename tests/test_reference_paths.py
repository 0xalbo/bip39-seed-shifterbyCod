"""A03/B02. Exercise the separate-path instructions on the Restore form."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase, OfflineBrowserCase
from test_wallet_vectors import RECEIVE, WORDS


# Additional public BIP84 examples computed outside the app with embit 0.8.0.
# Derive P2WPKH from the same English zero-entropy mnemonic, no passphrase.
MAIN = "m/84'/0'/0'/0/"
TEST = "m/84'/1'/0'/0/"
THREE = "bc1qgl5vlg0zdl7yvprgxj9fevsc6q6x5dmcyk3cn3"
FOUR = "bc1qm97vqzgj934vnaq9s53ynkyf9dgr05rargr04n"
TEST_ZERO = "tb1q6rz28mcfaxtmd6v789l9rrlrusdprr9pqcpvkl"


class ReferencePathCases:
    def test_workbench_start_index(self):
        self.exercise("workbench", "#index", "3")

    def test_expert_custom_path(self):
        self.exercise("expert", "#custom", MAIN + "3")

    def exercise(self, edition, selector, next_path):
        page = self.open_page(f"release/{edition}.html")
        page.locator("#restore").click()
        self.check_help(page.locator("main"))
        page.locator("#words").fill(WORDS)
        page.locator("#empty").check()
        page.locator("#source").select_option("trusted")
        page.locator("#count").select_option("1")
        first = page.locator("#reference")
        second = page.locator("#reference2")
        network = page.locator("#network")
        if selector == "#custom":
            page.get_by_text("Exact custom path", exact=True).click()
        path = page.locator(selector)
        self.results = page.locator("#derive + div")

        # A record for mainnet index 0 cannot verify testnet index 0.
        first.fill(RECEIVE[0])
        self.compare("partial", [MAIN + "0"], [RECEIVE[0]])
        network.select_option("testnet")
        self.compare("mismatch", [TEST + "0"], [TEST_ZERO])
        network.select_option("mainnet")
        self.compare("partial", [MAIN + "0"], [RECEIVE[0]])

        # Check a separate record at index 3, using only the first field.
        path.fill(next_path)
        self.compare("mismatch", [MAIN + "3"], [THREE])
        first.fill(THREE)
        expect(second).to_have_value("")
        self.compare("partial", [MAIN + "3"], [THREE])

        # Two consecutive paths can be compared together. The same two
        # references must fail if we change the selected paths back to 0, 1.
        page.locator("#count").select_option("2")
        second.fill(FOUR)
        self.compare("matched", [MAIN + "3", MAIN + "4"], [THREE, FOUR])
        path.fill("0" if selector == "#index" else "")
        self.compare("mismatch", [MAIN + "0", MAIN + "1"], RECEIVE)

    def compare(self, state, paths, addresses):
        expect(self.results.locator(".address, [data-reference-state], button, details")).to_have_count(0)
        self.page.get_by_role("button", name="Verify backup").click()
        expect(self.results.locator(".address > code")).to_have_text(paths)
        expect(self.results.locator(".address > strong")).to_have_text(addresses)
        self.check_status(state, len(paths))


class BaselineReferencePaths(ReferencePathCases, OfflineBrowserCase):
    def check_help(self, main):
        expect(main).to_contain_text("Compare full addresses at the first two selected paths.")
        expect(main).not_to_contain_text("nonconsecutive")

    def check_status(self, state, count):
        # The original conflates both valid cases and catches wrong paths.
        text = "Full address mismatch" if state == "mismatch" else "Full reference match"
        expect(self.results.get_by_text(text)).to_be_visible()


class CandidateReferencePaths(ReferencePathCases, CandidateBrowserCase):
    def test_separate_checks_cannot_resolve_a_failed_pair(self):
        for edition in ("expert", "workbench"):
            with self.subTest(edition=edition):
                page = self.open_page(f"release/{edition}.html")
                page.locator("#restore").click()
                page.locator("#words").fill(WORDS)
                page.locator("#empty").check()
                page.locator("#source").select_option("trusted")
                first, second = page.locator("#reference"), page.locator("#reference2")
                first.fill(RECEIVE[0])
                second.fill(THREE)
                results = page.locator("#derive + div")
                summary = results.locator("[data-reference-state]")
                page.locator("#derive").click()
                expect(summary).to_have_attribute("data-reference-state", "mismatch")
                expect(results.locator(".comparison")).to_have_text(["Match", "Mismatch"])

                second.fill("")
                page.locator("#count").select_option("1")
                for index, address in (("0", RECEIVE[0]), ("3", THREE)):
                    page.locator("#index").fill(index)
                    first.fill(address)
                    page.locator("#derive").click()
                    expect(summary).to_have_attribute("data-reference-state", "pending")
                    expect(results.locator(".comparison")).to_have_text("Match")
                    expect(results.locator("button, details")).to_have_count(0)
                    expect(summary).to_contain_text("consecutive paths together")
                    expect(summary).to_contain_text("Separate checks cannot resolve a failed pair.")

                page.locator("#count").select_option("2")
                second.fill(FOUR)
                page.locator("#derive").click()
                expect(summary).to_have_attribute("data-reference-state", "matched")
                expect(results.locator("#reveal")).to_be_enabled()

    def check_help(self, main):
        expect(main).to_contain_text("The second field checks the next consecutive path.")
        expect(main).to_contain_text(
            "For nonconsecutive paths, select each path separately and use the first field each time."
        )

    def check_status(self, state, count):
        status = self.results.locator("[data-reference-state]")
        expect(status).to_have_attribute("data-reference-state", state)
        expect(status).to_be_visible()
        if state == "partial":
            expect(status).to_contain_text("Partial check")
            expect(status).to_contain_text("Compared 1 of 1 displayed address.")
        elif state == "matched":
            expect(status).to_contain_text("Two addresses match")
        else:
            expect(status).to_contain_text("Full address mismatch")
            expect(self.results.locator("button, details, a, canvas, img")).to_have_count(0)
        label = "Mismatch" if state == "mismatch" else "Match"
        expect(self.results.locator(".comparison:visible")).to_have_text([label] * count)
