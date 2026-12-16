"""A03/B02. Transfer only public descriptors after a corrected comparison."""

from embit import bip32, bip39
from embit.descriptor import Descriptor
from embit.descriptor.checksum import add_checksum
from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase
from test_wallet_vectors import CHANGE, RECEIVE, WORDS


PROFILES = {"44": "pkh({})", "49": "sh(wpkh({}))", "84": "wpkh({})", "86": "tr({})"}


def reference_pair(script):
    # Build expectations independently of the app from the public BIP84 fixture.
    root = bip32.HDKey.from_seed(bip39.mnemonic_to_seed(WORDS))
    path = f"{script}'/0'/0'"
    account = root.derive("m/" + path).to_public().to_base58()
    origin = f"[{root.my_fingerprint.hex()}/{path}]{account}"
    pair = []
    for branch in (0, 1):
        body = PROFILES[script].format(f"{origin}/{branch}/*")
        descriptor = Descriptor.from_string(body)
        pair.append((add_checksum(body), [descriptor.derive(i).address() for i in range(2)]))
    return pair


class DescriptorInteropTests(CandidateBrowserCase):
    def test_expert(self):
        self.exercise("expert")

    def test_workbench(self):
        self.exercise("workbench")

    def exercise(self, edition):
        for script in PROFILES:
            with self.subTest(script=script):
                pair = reference_pair(script)
                receive, change = pair[0][1], pair[1][1]
                if script == "84":
                    self.assertEqual(receive, RECEIVE)
                    self.assertEqual(change[0], CHANGE)
                records = self.corrected_descriptors(edition, script, receive, change[0])
                for branch, (expected, addresses) in enumerate(pair):
                    with self.subTest(branch=branch):
                        # Includes wrapper, origin, account, wildcard and checksum.
                        self.assertTrue(records[branch] == expected, "Descriptor differs from embit")
                        self.check_watch(script, branch, records[branch], addresses)

    def corrected_descriptors(self, edition, script, receive, wrong):
        page = self.open_page(f"release/{edition}.html")
        page.locator("#restore").click()
        page.locator("#words").fill(WORDS)
        page.locator("#empty").check()
        page.locator("#script").select_option(script)
        page.locator("#source").select_option("trusted")
        page.locator("#reference").fill(receive[0])
        second = page.locator("#reference2")
        second.fill(wrong)
        page.locator("#derive").click()
        state = page.locator("[data-reference-state]")
        exports = page.get_by_text("Watch-only exports", exact=True)
        expect(state).to_have_attribute("data-reference-state", "mismatch")
        expect(exports).to_have_count(0)
        second.fill(receive[1])
        expect(page.locator(".address")).to_have_count(0)
        page.locator("#derive").click()
        expect(state).to_have_attribute("data-reference-state", "matched")
        expect(page.locator(".address > strong")).to_have_text(receive)
        exports.click()
        return [
            page.get_by_text(f"{label} descriptor", exact=True).locator("+ code").inner_text()
            for label in ("Receive", "Change")
        ]

    def check_watch(self, script, branch, record, addresses):
        page = self.open_page("release/watch-only.html")
        page.locator("#script").select_option(script)
        page.locator("#change").select_option(str(branch))
        page.locator("#count").select_option("2")
        field = page.locator("#xpub")
        field.fill(record)
        page.locator("#derive").click()
        expect(page.locator(".address > strong")).to_have_text(addresses)

        # Mistype one fingerprint digit while preserving syntax and checksum text.
        i = record.index("[") + 1
        digit = "0" if record[i] != "0" else "1"
        field.fill(record[:i] + digit + record[i + 1:])
        expect(page.locator(".address")).to_have_count(0)
        page.locator("#derive").click()
        expect(page.get_by_role("alert")).to_contain_text("invalid descriptor checksum")
        expect(page.locator(".address")).to_have_count(0)
