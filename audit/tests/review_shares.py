"""A04 offline check. Run with Python -B and the reviewed developer checkout as argument.
Uses the pinned audit packages and local Chromium. The developer builder
and imports are read from the selected Git object. No application data is logged or saved.
"""

import hashlib
from dataclasses import replace
from importlib.metadata import version
from itertools import combinations, product
import json
import sys

from embit import bip39
from playwright.sync_api import sync_playwright
from shamir_mnemonic import combine_mnemonics, generate_mnemonics
from shamir_mnemonic.share import Share

from review_fixture import candidate
from verify_release import chromium

COUNTS = {}
STAGE = "fixture"
EDITIONS = ["expert", "workbench"]


def check(ok, label):
    if not ok:
        raise AssertionError(label)
    COUNTS[label] = COUNTS.get(label, 0) + 1


def manifest_hash(pages):
    manifest = "".join(
        f"{hashlib.sha256(body).hexdigest()}  {name}\n"
        for name, body in sorted(pages.items())
    ).encode("ascii")
    return hashlib.sha256(manifest).hexdigest()


def open_page(browser, pages, name, events):
    context = browser.new_context(
        offline=True, service_workers="block", accept_downloads=False
    )
    context.set_default_timeout(7000)
    url = f"https://a04.invalid/release/{name}.html"

    def local(route):
        req = route.request
        if req.method == "GET" and req.resource_type == "document" and req.url == url:
            return route.fulfill(
                content_type="text/html; charset=utf-8",
                body=pages[f"release/{name}.html"],
            )
        events.append(1)
        route.abort()

    context.route("**/*", local)
    context.on("weberror", lambda _: events.append(1))
    page = context.new_page()
    for evt in ("download", "popup", "websocket"):
        page.on(evt, lambda _: events.append(1))
    page.goto(url)
    if name != "wallet-record":
        page.get_by_text("Split backup", exact=True).click()
    return page


def app_members(page, entropy, size):
    check(page.input_value("#threshold") == "2", "creation_default")
    page.fill("#original", bip39.mnemonic_from_bytes(entropy))
    page.select_option("#threshold", str(size))
    page.check("#trust")
    page.click("#make")
    parts = []
    for member in range(size):
        page.click("#showShare")
        instructions = page.inner_text("main")
        check(
            "Assign a unique set label" in instructions
            and "Labels cannot authenticate shares" in instructions,
            "label_guidance",
        )
        words = page.inner_text("#shareWords")
        item = Share.from_mnemonic(words)
        check(
            (
                item.index,
                item.group_index,
                item.group_count,
                item.group_threshold,
                item.member_threshold,
                item.extendable,
                item.iteration_exponent,
            )
            == (member, 0, 1, 1, 2, True, 1),
            "member_profile",
        )
        parts.append(words)
        page.fill("#verifyShare", words)
        page.click("#nextShare")
    page.get_by_role("heading", name="Transcription complete").wait_for()
    check(page.locator("#verifyShare,#shareWords").count() == 0, "transcription_end")
    page.context.close()
    return parts


def rejection(page, text, label):
    page.click("#combine")
    page.get_by_role("alert").filter(has_text=text).first.wait_for()
    check(
        page.locator("#words,.address,#reveal").count() == 0
        and page.is_enabled("#combine"),
        label,
    )


def read_pair(page, a, b, entropy, size, with_third, label):
    page.click("#drill")
    check(
        page.input_value("#profile") == ""
        and page.input_value("#threshold") == ""
        and page.locator("#threshold[required]").count() == 1,
        "blank_drill",
    )
    page.fill("#shareA", a)
    page.fill("#shareB", b)
    if label == "reference_to_app":
        page.select_option("#threshold", str(size))
        rejection(page, "choose the recorded profile", "reject_missing_profile")
        page.select_option("#threshold", "")
    page.select_option("#profile", label="BIP39 Entropy EN v1")
    rejection(page, "Choose the recorded set size", "reject_missing_size")
    if with_third:
        page.select_option("#threshold", "2")
        rejection(page, "Invalid share", "reject_member_three_in_two")
    page.select_option("#threshold", str(size))
    page.click("#combine")
    check(
        page.input_value("#words") == bip39.mnemonic_from_bytes(entropy)
        and page.locator(".address").count() == 0
        and not page.is_checked("#empty"),
        label,
    )
    page.context.close()


def check_length(page, first, second, short_first):
    # These are disposable reference members. Re-encode and parse them again to
    # check both checksums and isolate the length test from the identifier test.
    a = Share.from_mnemonic(first)
    b = replace(Share.from_mnemonic(second), identifier=a.identifier)
    b = Share.from_mnemonic(b.mnemonic())
    check(
        a.identifier == b.identifier
        and a.index != b.index
        and sorted([len(a.value), len(b.value)]) == [16, 32],
        "equal_id_checked_lengths",
    )
    page.click("#drill")
    page.select_option("#threshold", "2")
    page.select_option("#profile", label="BIP39 Entropy EN v1")
    page.fill("#shareA", a.mnemonic())
    page.fill("#shareB", b.mnemonic())
    rejection(
        page,
        "identifiers or lengths differ",
        "reject_short_long" if short_first else "reject_long_short",
    )
    page.context.close()


def run():
    global STAGE
    pages = candidate()
    check(len(pages) == 7, "manifest")
    events = []
    with sync_playwright() as engine:
        browser = engine.chromium.launch(executable_path=chromium())
        report = {
            "manifest_sha256": manifest_hash(pages),
            "python": sys.version.split()[0],
            "chromium": browser.version,
            **{dep: version(dep) for dep in ("embit", "shamir-mnemonic", "playwright")},
        }

        def load(name):
            return open_page(browser, pages, name, events)

        STAGE = "paper label guidance"
        record = load("wallet-record")
        check(
            record.locator(".plan dd").all_text_contents() == [""] * 7
            and "Labels cannot authenticate shares" in record.inner_text("main"),
            "record",
        )
        record.context.close()
        pairs = {}
        for length, size in product((16, 32), (2, 3)):
            # Public descending pattern, high first byte and trailing zero.
            entropy = bytes(255 - 255 * i // (length - 1) for i in range(length))
            (reference,) = generate_mnemonics(
                1,
                [(2, size)],
                entropy,
                passphrase=b"",
                extendable=True,
                iteration_exponent=1,
            )
            if size == 2:
                pairs[length] = reference
            for edition in EDITIONS:
                other = EDITIONS[1 - EDITIONS.index(edition)]
                STAGE = "app transcription"
                parts = app_members(load(edition), entropy, size)
                for i, j in combinations(range(size), 2):
                    STAGE = "app to reference"
                    check(
                        combine_mnemonics([parts[j], parts[i]], passphrase=b"")
                        == entropy,
                        "app_to_reference",
                    )
                    STAGE = "reference to app"
                    read_pair(
                        load(edition),
                        reference[i],
                        reference[j],
                        entropy,
                        size,
                        j == 2,
                        "reference_to_app",
                    )
                    STAGE = "opposite edition"
                    read_pair(
                        load(other),
                        parts[j],
                        parts[i],
                        entropy,
                        size,
                        j == 2,
                        "opposite_edition",
                    )
        STAGE = "same identifier, different lengths"
        for edition in EDITIONS:
            for short_first in (True, False):
                lengths = (16, 32) if short_first else (32, 16)
                check_length(
                    load(edition),
                    pairs[lengths[0]][0],
                    pairs[lengths[1]][1],
                    short_first,
                )
        browser.close()
    STAGE = "event checks"
    check(not events, "unexpected_events_absent")
    print(json.dumps({**report, "checks": COUNTS}, sort_keys=True, indent=2))


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print(
            json.dumps(
                {"failed_stage": STAGE, "type": type(exc).__name__, "completed": COUNTS}
            )
        )
        raise SystemExit(1) from None
