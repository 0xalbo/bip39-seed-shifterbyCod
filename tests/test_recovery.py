"""A03 and B02. Compare the imported Restore UI with the development prototype."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase, OfflineBrowserCase
from test_wallet_vectors import CHANGE, RECEIVE, WORDS


class RecoveryCases:
    def test_expert(self):
        self.exercise("expert")

    def test_workbench(self):
        self.exercise("workbench")

    def open_restore(self, edition):
        page = self.open_page(f"release/{edition}.html")
        page.get_by_role("button", name="Restore & verify").click()
        page.locator("#words").fill(WORDS)
        page.locator("#empty").check()
        self.results = page.locator("#derive + div")
        self.rows = self.results.locator(".address")
        page.locator("#source").select_option("trusted")
        return page.locator("#reference"), page.locator("#reference2")

    def exercise(self, edition):
        first, second = self.open_restore(edition)
        page = self.page
        self.check_result("unverified", ["Unchecked", "Unchecked"])
        first.fill(RECEIVE[0])
        self.check_result("partial", ["Match", "Unchecked"])
        second.fill(RECEIVE[1])
        self.check_result("matched", ["Match", "Match"])

        # Change only the suspect field. Editing must clear the prior result,
        # and a successful new comparison must restore normal actions.
        for index, field in enumerate([first, second]):
            with self.subTest(wrong_reference=index + 1):
                field.fill(CHANGE)
                self.expect_cleared()
                labels = ["Match", "Match"]
                labels[index] = "Mismatch"
                self.check_result("mismatch", labels)
                field.fill(RECEIVE[index])
                self.expect_cleared()
                self.check_result("matched", ["Match", "Match"])
                self.expect_actions()

        page.locator("#count").select_option("5")
        self.expect_cleared()
        self.check_result("matched", ["Match", "Match"] + ["Unchecked"] * 3)
        page.locator("#count").select_option("1")
        page.get_by_role("button", name="Verify backup").click()
        expect(page.get_by_text("choose at least two rows")).to_be_visible()
        self.expect_cleared()
        page.locator("#count").select_option("2")
        page.locator("#source").select_option("practice")
        self.check_result("rehearsal", ["Rehearsal match", "Rehearsal match"])
        second.fill(CHANGE)
        self.check_result("mismatch", ["Rehearsal match", "Mismatch"])

    def check_result(self, state, labels):
        self.page.get_by_role("button", name="Verify backup").click()
        paths = [f"m/84'/0'/0'/0/{i}" for i in range(len(labels))]
        expect(self.rows.locator(":scope > code")).to_have_text(paths)
        expect(self.rows.locator(":scope > strong")).to_have_count(len(labels))
        for i, address in enumerate(RECEIVE):
            expect(self.rows.nth(i).locator(":scope > strong")).to_have_text(address)
        self.expect_comparison(state, labels)

    def expect_cleared(self):
        expect(self.rows).to_have_count(0)
        expect(self.results.locator("[data-reference-state], button, details, a")).to_have_count(0)

    def expect_actions(self):
        # Inspect availability without opening a disclosure, saving or revealing.
        expect(self.results.locator("#reveal")).to_be_enabled()
        expect(self.results.get_by_text("Save public CSV", exact=True)).to_be_enabled()
        expect(self.results.get_by_text("Watch-only exports", exact=True)).to_have_count(1)
        expect(self.results.get_by_text("Public key & QR", exact=True)).to_have_count(2)


class BaselineRecoveryTests(RecoveryCases, OfflineBrowserCase):
    """Characterize the old behavior. Passing here reproduces the issues."""

    def expect_comparison(self, state, labels):
        full = ("Full reference match at the selected path(s). "
                "Verify the network and source separately.")
        message = {
            "unverified": "Valid structure, wallet identity unverified.",
            "partial": full,
            "matched": full,
            "rehearsal": "Rehearsal match only. Wallet identity is not independently verified.",
            "mismatch": ("Wrong wallet or settings. Full address mismatch. "
                         "Stop and check the backup, passphrase, network and path."),
        }
        expect(self.results.get_by_text(message[state], exact=True)).to_be_visible()
        if state == "mismatch":
            self.expect_actions()


class CandidateRecoveryTests(RecoveryCases, CandidateBrowserCase):
    def test_trusted_mismatch_requires_fresh_trusted_pair(self):
        for edition in ("expert", "workbench"):
            with self.subTest(edition=edition):
                first, second = self.open_restore(edition)
                first.fill(RECEIVE[0])
                second.fill(CHANGE)
                self.check_result("mismatch", ["Match", "Mismatch"])
                second.fill("")
                self.expect_cleared()
                self.check_result("pending", ["Match", "Unchecked"])
                self.page.locator("#source").select_option("practice")
                second.fill(RECEIVE[1])
                self.expect_cleared()
                self.check_result("pending", ["Rehearsal match", "Rehearsal match"])
                self.page.locator("#source").select_option("trusted")
                self.expect_cleared()
                self.check_result("matched", ["Match", "Match"])
                self.expect_actions()

    def expect_comparison(self, state, labels):
        summary = self.results.locator("[data-reference-state]")
        expect(summary).to_be_visible()
        expect(summary).to_have_attribute("data-reference-state", state)
        message = {
            "unverified": "wallet identity unverified",
            "partial": "Partial check",
            "matched": "Two addresses match",
            "rehearsal": "Rehearsal match only",
            "mismatch": "Full address mismatch",
            "pending": "An earlier mismatch is unresolved",
        }
        expect(summary).to_contain_text(message[state], use_inner_text=True)
        checked = len(labels) - labels.count("Unchecked")
        expect(summary).to_have_attribute("data-checked", str(checked))
        expect(summary).to_contain_text(
            f"Compared {checked} of {len(labels)} displayed addresses.", use_inner_text=True
        )
        expect(self.rows.locator(".comparison:visible")).to_have_text(labels, use_inner_text=True)
        if state in ("mismatch", "pending"):
            expect(summary).to_have_attribute("role", "alert")
            expect(summary).to_contain_text("Exports and reveals are unavailable")
            expect(self.results.locator("button, details, a, canvas, img")).to_have_count(0)
