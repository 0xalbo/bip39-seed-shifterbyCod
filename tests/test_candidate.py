"""Compare the extracted application with the reviewed outputs and original."""

import base64
import hashlib
import re
import unittest
from html.parser import HTMLParser

from playwright.sync_api import expect

from development.build2 import application
from development.fixture import manifest
from development.patch import replace_once
from offline_browser import CandidateBrowserCase, OfflineBrowserCase, packaged_files
from test_wallet_vectors import RECEIVE, WORDS
from verify_baseline import ROOT


class InlinePolicy(HTMLParser):
    def __init__(self, document):
        super().__init__()
        self.policies = []
        self.digests = []
        self.links = []
        self.feed(document.decode("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "meta" and fields.get("http-equiv") == "Content-Security-Policy":
            self.policies.append(fields["content"])
        if tag == "a":
            self.links.append(fields["href"])

    def handle_data(self, data):
        if self.cdata_elem in ("script", "style"):
            digest = base64.b64encode(hashlib.sha256(data.encode()).digest()).decode()
            self.digests.append(f"{self.cdata_elem}-src 'sha256-{digest}'")


class ReviewFixtureTests(unittest.TestCase):
    def test_reproducible_seven_inputs(self):
        expected = (ROOT / "development" / "BUILD2_SHA256SUMS").read_bytes()
        files = {name: body for name, body in packaged_files().items()
                 if name.endswith(".html") or name == "START-HERE.txt"}
        self.assertEqual(len(files), 7)
        self.assertEqual(manifest(files), expected)
        self.assertEqual(application(), files)
        for path, body in files.items():
            self.assertNotEqual((ROOT / path).read_bytes(), body)

    def test_all_policies_and_relative_links(self):
        files = packaged_files()
        count = 0
        for path, body in files.items():
            if not path.endswith(".html"):
                continue
            with self.subTest(path=path):
                page = InlinePolicy(body)
                old = InlinePolicy((ROOT / path).read_bytes())
                self.assertEqual(len(page.policies), 1)
                self.assertEqual(len(page.digests), len(old.digests))
                policy = old.policies[0]
                for before, after in zip(old.digests, page.digests, strict=True):
                    policy = policy.replace(before, after)
                    count += 1
                self.assertEqual(page.policies[0], policy)
                self.assertIn("connect-src 'none'", policy)
                if path == "index.html":
                    self.assertCountEqual(page.links, [p for p in files if p.startswith("release/")])
        self.assertEqual(count, 9)

    def test_ambiguous_or_missing_anchor_stops_build(self):
        for text in ("", "xx"):
            with self.assertRaises(ValueError):
                replace_once(text, "x", "y")


class OriginalGuidance(OfflineBrowserCase):
    def test_c02_raw_modes_keep_word_spacing_advice(self):
        for edition in ("workbench", "expert"):
            page = self.open_page(f"release/{edition}.html")
            page.locator("#restore").click()
            field = page.locator("#words")
            for mode in ("hex", "binary"):
                with self.subTest(edition=edition, mode=mode):
                    page.locator("#inputMode").select_option(mode)
                    advice = "single spaces between words"
                    expect(field).to_have_accessible_name(re.compile(advice))
                    expect(field.locator("..")).to_contain_text(advice, use_inner_text=True)


class CandidateGuidance(CandidateBrowserCase):
    def test_default_creation_count(self):
        for edition in ("workbench", "expert"):
            with self.subTest(edition=edition):
                page = self.open_page(f"release/{edition}.html")
                page.locator("#create").click()
                page.locator("main input[type=checkbox]").check()
                page.get_by_role("button", name="Start private session").click()
                expect(page.locator("#count")).to_have_value("2")
                page.locator("#count").select_option("1")
                expect(page.locator("#count")).to_have_value("1")

    def test_restore_format_labels_and_separate_path_checks(self):
        # C02. Start with a populated result, then cover every ordered switch
        # once. Each representation is the same public BIP84 test vector.
        formats = {
            "words": ("single spaces between words", WORDS),
            "hex": ("hexadecimal digits without spaces or separators", "00" * 16),
            "binary": ("binary digits (0 or 1) without spaces or separators", "0" * 128),
        }
        for edition in ("workbench", "expert"):
            page = self.open_page(f"release/{edition}.html")
            page.locator("#restore").click()
            expect(page.locator("main")).to_contain_text("For nonconsecutive paths")
            page.locator("#empty").check()
            words = page.locator("#words")
            mode_select = page.locator("#inputMode")
            results = page.locator("#derive + div")
            qr = page.get_by_role("button", name="Read QR code", exact=True)
            words.fill(WORDS)
            page.locator("#derive").click()
            expect(results.locator(".address > strong")).to_have_text(RECEIVE)
            for mode in ("hex", "binary", "words", "binary", "hex", "words"):
                with self.subTest(edition=edition, previous=mode_select.input_value(), mode=mode):
                    label, value = formats[mode]
                    mode_select.select_option(mode)
                    expect(words).to_have_value("")
                    expect(results.locator(".address, [data-reference-state], button, details")).to_have_count(0)
                    expect(words).to_have_accessible_name(re.compile(re.escape(label)))
                    expect(words.locator("..")).to_contain_text(label, use_inner_text=True)
                    if mode == "words":
                        expect(qr).to_be_visible()
                    else:
                        expect(qr).to_be_hidden()
                    words.fill(value)
                    page.locator("#derive").click()
                    expect(results.locator(".address > strong")).to_have_text(RECEIVE)
