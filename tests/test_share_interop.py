"""A04. Cross-implementation checks of the English BIP39 entropy profile.

Every backup uses a public byte pattern. Keep generated shares in memory only.
"""

from dataclasses import replace
from itertools import combinations, product

from embit import bip39
from playwright.sync_api import expect
from shamir_mnemonic import MnemonicError, combine_mnemonics, generate_mnemonics
from shamir_mnemonic.share import Share
from shamir_mnemonic.wordlist import WORDLIST

from share_ui import EDITIONS, ShareUI


def reference_set(entropy, size, **options):
    group, = generate_mnemonics(1, [(2, size)], entropy, passphrase=b"", **options)
    return group


def parse_share(words):
    try:
        return Share.from_mnemonic(words)
    except MnemonicError:
        # Reference library errors can contain fragments of a mnemonic.
        raise AssertionError("Reference parser rejected an app share") from None


class InteropTests(ShareUI):
    def submit_pair(self, edition, size, first, second, *, profile=True):
        page = self.start(edition)
        page.click("#drill")
        if profile:
            page.select_option("#profile", label="BIP39 Entropy EN v1")
        page.select_option("#threshold", str(size))
        self.fill_share("#shareA", first)
        self.fill_share("#shareB", second)
        page.click("#combine")
        return page

    def check_recovery(self, edition, size, first, second, expected):
        page = self.submit_pair(edition, size, first, second)
        self.assertTrue(page.input_value("#words") == expected,
                        "Restored backup differs from reference")
        expect(page.locator(".address")).to_have_count(0)
        expect(page.locator("#empty")).not_to_be_checked()

    def test_app_to_reference(self):
        for edition, length, size in product(EDITIONS, (16, 32), (2, 3)):
            with self.subTest(edition=edition, length=length, size=size):
                # Distinct bytes expose truncation, order and leading-zero errors.
                entropy = bytes(range(length))
                backup = bip39.mnemonic_from_bytes(entropy)
                shares = self.make_shares(edition, backup, size)
                for index, words in enumerate(shares):
                    member = parse_share(words)
                    self.assertEqual(member.index, index)
                    self.assertEqual(member.group_index, 0)
                    self.assertEqual(member.group_threshold, 1)
                    self.assertEqual(member.group_count, 1)
                    self.assertEqual(member.member_threshold, 2)
                    self.assertTrue(member.extendable)
                    self.assertEqual(member.iteration_exponent, 1)
                for pair in combinations(shares, 2):
                    try:
                        recovered = combine_mnemonics(pair, passphrase=b"")
                    except MnemonicError:
                        raise AssertionError("Reference recovery rejected app pair") from None
                    self.assertTrue(recovered == entropy, "Recovered entropy differs")

    def test_cross_edition_recovery(self):
        # Use a different byte pattern ending in zero. Open a fresh drill in
        # the other edition for every pair and compare with the original.
        for (sender, receiver), length, size in product(
            (EDITIONS, EDITIONS[::-1]), (16, 32), (2, 3)
        ):
            with self.subTest(sender=sender, receiver=receiver, length=length, size=size):
                backup = bip39.mnemonic_from_bytes(bytes(reversed(range(length))))
                shares = self.make_shares(sender, backup, size)
                for a, b in combinations(range(size), 2):
                    with self.subTest(pair=(a + 1, b + 1)):
                        self.check_recovery(receiver, size, shares[a], shares[b], backup)

    def test_reference_to_app_in_reverse_member_order(self):
        for length, size in product((16, 32), (2, 3)):
            entropy = bytes(range(length))
            expected = bip39.mnemonic_from_bytes(entropy)
            shares = reference_set(entropy, size, extendable=True, iteration_exponent=1)
            for edition in EDITIONS:
                for a, b in combinations(range(size), 2):
                    with self.subTest(edition=edition, length=length, size=size, pair=(b + 1, a + 1)):
                        self.check_recovery(edition, size, shares[b], shares[a], expected)

    def test_rejects_incompatible_and_incomplete_sets(self):
        first, second = reference_set(bytes(range(16)), 2)
        different = reference_set(bytes(reversed(range(16))), 2)[1]
        # Identifier collisions are possible. Make this a distinct-ID case.
        member = parse_share(second)
        if parse_share(different).identifier == member.identifier:
            different = replace(parse_share(different), identifier=member.identifier ^ 1).mnemonic()
        damaged = second.split()
        damaged[-1] = WORDLIST[(WORDLIST.index(damaged[-1]) + 1) % len(WORDLIST)]
        # Match the identifier and recalculate the checksum. A rejection
        # must exercise the length difference, not an unrelated ID mismatch.
        longer = parse_share(reference_set(bytes(range(32)), 2)[1])
        long_member = replace(longer, identifier=member.identifier).mnemonic()
        # Parse both submitted strings to check their checksums and metadata
        # before attributing a rejection to the payload lengths.
        short, long = parse_share(first), parse_share(long_member)
        self.assertEqual(short.identifier, long.identifier)
        self.assertNotEqual(short.index, long.index)
        self.assertEqual((len(short.value), len(long.value)), (16, 32))
        old_profile = reference_set(bytes(16), 2, extendable=False)
        other_exponent = reference_set(bytes(16), 2, iteration_exponent=0)
        cases = (
            ("missing", first, "", "Invalid share"),
            ("duplicate", first, first, "Duplicate member"),
            ("short", first, " ".join(second.split()[:-1]), "Invalid share"),
            ("checksum", first, " ".join(damaged), "Invalid share"),
            ("different sets", first, different, "identifiers or lengths differ"),
            ("different lengths", first, long_member, "identifiers or lengths differ"),
            ("different lengths reversed", long_member, first, "identifiers or lengths differ"),
            ("nonextendable", *old_profile, "Invalid share"),
            ("wrong exponent", *other_exponent, "Invalid share"),
            ("no profile", first, second, "choose the recorded profile"),
        )
        for edition in EDITIONS:
            for case, a, b, message in cases:
                with self.subTest(edition=edition, case=case):
                    page = self.submit_pair(edition, 2, a, b, profile=case != "no profile")
                    expect(page.get_by_role("alert")).to_contain_text(message)
                    expect(page.locator("#words, #reveal, .address")).to_have_count(0)
                    expect(page.locator("#combine")).to_be_enabled()
