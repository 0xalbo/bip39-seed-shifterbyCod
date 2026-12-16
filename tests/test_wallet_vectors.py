"""Exercise the packaged Restore & verify UI using public test data only."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase, OfflineBrowserCase


# BIP84 test vectors, account 0, English BIP39 zero entropy and no passphrase.
# https://github.com/bitcoin/bips/blob/master/bip-0084.mediawiki#test-vectors
WORDS = "abandon " * 11 + "about"
RECEIVE = [
    "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
    "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g",
]
CHANGE = "bc1q8c6fshw2dlwun7ekn9qwf37cu2rn755upcp6el"

# Additional fixtures from the first two English test vectors, plus a space
# variation. https://github.com/trezor/python-mnemonic/blob/master/vectors.json
# Addresses independently calculated with Python hashlib, hmac, cryptography
# (secp256k1), BIP32 and BIP173 at the BIP84 paths asserted in each test.
WORDS_7F = "legal winner thank year wave sausage worth useful legal winner thank yellow"
CHANGE_7F = "bc1qadmm9kmte03vj7fzasr4x5r642j02t875mgv03"
TREZOR_RECEIVE = "bc1qv5rmq0kt9yz3pm36wvzct7p3x6mtgehjul0feu"
TREZOR_SPACE_RECEIVE = "bc1q43mky7ahmlr5cuakvauexgmeflu9gmt03yztyu"


class WalletVectors:
    def restore(self, edition, *, empty_passphrase=True):
        page = self.open_page(f"release/{edition}.html")
        page.get_by_role("button", name="Restore & verify").click()
        if empty_passphrase:
            page.get_by_label("Use an empty passphrase").check()
        return page

    def verify(self):
        self.page.get_by_role("button", name="Verify backup").click()

    def expect_addresses(self, branch, addresses):
        rows = self.page.locator(".address")
        paths = [f"m/84'/0'/0'/{branch}/{i}" for i in range(len(addresses))]
        expect(rows.locator(":scope > code")).to_have_text(paths)
        expect(rows.locator(":scope > strong")).to_have_text(addresses)
        expect(self.page.get_by_text("Bitcoin · mainnet · BIP84", exact=True)).to_be_visible()

    def test_bip84_receive_then_bad_bip39_checksum(self):
        page = self.restore("workbench")
        page.locator("#words").fill(WORDS)
        self.verify()
        self.expect_addresses(0, RECEIVE)
        expect(page.get_by_text("wallet identity unverified")).to_be_visible()

        # All words are in the BIP39 list. Only the checksum is wrong.
        page.locator("#words").fill(" ".join(["abandon"] * 12))
        expect(page.locator(".address")).to_have_count(0)
        self.verify()
        expect(page.get_by_text("Invalid BIP39 checksum")).to_be_visible()
        expect(page.locator(".address")).to_have_count(0)
        expect(page.get_by_role("button", name="Reveal words")).to_have_count(0)

    def test_bip84_change_from_equivalent_entropy_formats(self):
        page = self.restore("expert")
        page.get_by_label("Branch").select_option(label="Change")
        page.get_by_label("Address count").select_option(label="1")
        # Include mixed bits so that bit-order mistakes cannot pass on zeros.
        cases = [
            ("words", WORDS, CHANGE),
            ("words", WORDS_7F, CHANGE_7F),
            ("hex", "7f" * 16, CHANGE_7F),
            ("binary", "01111111" * 16, CHANGE_7F),
        ]
        for index, (mode, backup, expected) in enumerate(cases):
            with self.subTest(mode=mode, example=index):
                page.get_by_label("Format").select_option(mode)
                page.locator("#words").fill(backup)
                expect(page.locator(".address")).to_have_count(0)
                self.verify()
                self.expect_addresses(1, [expected])

    def test_rehearsal_and_two_address_identity_check(self):
        page = self.restore("expert")
        page.locator("#words").fill(WORDS)
        page.get_by_label("First address (optional)").fill(RECEIVE[0])
        second = page.get_by_label("Next address (optional)")
        second.fill(RECEIVE[1])
        self.verify()
        expect(page.get_by_text("Rehearsal match only")).to_be_visible()

        page.get_by_label("Reference source").select_option("trusted")
        self.verify()
        match = page.get_by_text(self.trusted_message)
        expect(match).to_be_visible()
        second.fill(CHANGE)
        expect(match).to_have_count(0)
        self.verify()
        expect(page.get_by_text("Full address mismatch")).to_be_visible()
        expect(match).to_have_count(0)

    def test_bip39_nfkd_preserves_trailing_space(self):
        cases = [
            ("TREZOR", TREZOR_RECEIVE),
            ("ＴＲＥＺＯＲ", TREZOR_RECEIVE),
            ("TREZOR ", TREZOR_SPACE_RECEIVE),
        ]
        for edition in ("workbench", "expert"):
            page = self.restore(edition, empty_passphrase=False)
            page.locator("#words").fill(WORDS)
            page.get_by_label("Address count").select_option(label="1")
            for index, (passphrase, address) in enumerate(cases):
                with self.subTest(edition=edition, example=index):
                    page.get_by_label("Passphrase", exact=True).fill(passphrase)
                    expect(page.locator(".address")).to_have_count(0)
                    self.verify()
                    self.expect_addresses(0, [address])


class WalletVectorTests(WalletVectors, OfflineBrowserCase):
    trusted_message = "Full reference match"


class CandidateWalletVectors(WalletVectors, CandidateBrowserCase):
    trusted_message = "Two addresses match."
