"""A03/B02 on two pinned review fixtures. Observe availability only, no exports or reveals."""

import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version

from bip_utils import (
    Bip32Secp256k1,
    Bip39MnemonicGenerator,
    Bip39SeedGenerator,
    P2WPKHAddrEncoder,
)
from playwright.sync_api import sync_playwright

from review_fixture import candidate, FIRST, EXPECTED
from verify_release import chromium

pages = candidate()
fixture_hash = sha256(
    "".join(
        f"{sha256(data).hexdigest()}  {name}\n" for name, data in sorted(pages.items())
    ).encode()
).hexdigest()
first = fixture_hash == EXPECTED[FIRST]
url = "https://localhost/"
result = {
    "manifest_sha256": fixture_hash,
    "playwright": version("playwright"),
    "bip_utils": version("bip_utils"),
    "pages": {},
    "flows": [],
    "unexpected_events": [],
}


def vector(pattern, branch, count):
    phrase = str(Bip39MnemonicGenerator().FromEntropy(pattern))
    public = Bip32Secp256k1.FromSeed(Bip39SeedGenerator(phrase).Generate())
    base = f"m/84'/0'/0'/{branch}/"
    refs = []
    for i in range(count):
        key = public.DerivePath(base + str(i)).PublicKey().RawCompressed().ToBytes()
        refs.append(P2WPKHAddrEncoder.EncodeKey(key, hrp="bc"))
    return phrase, base, refs


# Public deterministic examples. The full-form input differs from the app demo.
words, prefix, records = vector(bytes(range(32, 48)), 0, 5)
demo = [vector(bytes(16), branch, 2)[2] for branch in (0, 1)]


def open_page(browser, edition):
    data = pages[f"release/{edition}.html"]
    result["pages"][edition] = sha256(data).hexdigest()
    page = browser.new_page(
        offline=True, accept_downloads=False, service_workers="block"
    )
    page.set_default_timeout(9000)
    errors = result["unexpected_events"]

    def route(r):
        if r.request.url == url and r.request.resource_type == "document":
            r.fulfill(body=data, content_type="text/html")
        else:
            errors.append(r.request.resource_type)
            r.abort()

    page.route("**/*", route)
    for event in ("pageerror", "popup", "websocket", "download"):
        page.on(event, lambda _, event=event: errors.append(event))
    page.goto(url)
    return page


def watch(browser):
    page = open_page(browser, "watch-only")
    page.get_by_role("button", name="Load public BIP84 example").click()
    page.get_by_label("Address count").select_option(label="2")
    rows = page.locator(".address strong")
    for branch in (0, 1):
        page.get_by_label("Branch").select_option(str(branch))
        assert rows.count() == 0
        page.get_by_role("button", name="Explore addresses").click()
        rows.nth(1).wait_for()
        assert rows.all_text_contents() == demo[branch]
        assert page.locator("[data-reference-state], #reveal, .comparison").count() == 0
    result["watch_only"] = "receive and change, four addresses, no comparison state"
    page.close()


def check(browser, edition, flow):
    page = open_page(browser, edition)
    loc = page.locator
    loc("#" + flow).click()
    panel = loc("#derive + div")
    cells = panel.locator(".address strong")
    actions = panel.locator("button, details, a, canvas, img, #reveal")
    summary = panel.locator("[data-reference-state]")
    if flow == "explore":
        page.get_by_role("button", name="Load public BIP84 example").click()
        loc("#count").select_option("2")
        loc("#derive").click()
        cells.nth(1).wait_for()
        assert cells.all_text_contents() == demo[0] and summary.count() == 0
        loc("#seedMode").click()
        loc("#agree").check()
        loc("#enter").click()
        loc("#count").select_option("2")
        loc("details:has(#source) > summary").click()
    loc("#words").fill(words)
    loc("#empty").check()
    loc("#source").select_option("trusted")
    fields = [loc("#reference"), loc("#reference2")]
    counts = Counter()
    pair_help = set()

    def compare(state, labels, start=0, single=False):
        assert cells.count() == actions.count() == summary.count() == 0
        loc("#derive").click()
        summary.wait_for()
        assert summary.get_attribute("data-reference-state") == state
        assert summary.get_attribute("data-checked") == str(
            2 - labels.count("Unchecked")
        )
        assert panel.locator(".comparison:visible").all_text_contents() == labels
        assert cells.all_text_contents() == records[start : start + 2]
        assert panel.locator(".address > code").all_text_contents() == [
            prefix + str(i) for i in range(start, start + 2)
        ]
        if state in ("mismatch", "pending"):
            assert summary.get_attribute("role") == "alert"
            assert actions.count() == 0
            if not single:
                pair_help.add("Separate checks cannot resolve" in summary.inner_text())
        if state == "matched" or state == "partial":
            assert panel.get_by_text("Save public CSV", exact=True).is_enabled()
            assert panel.get_by_text("Public key & QR", exact=True).count() == 2
            if flow == "restore":
                assert panel.locator("#reveal").is_enabled()
            else:
                assert panel.get_by_role("button", name="Next page").is_enabled()
        counts[state] += 1

    compare("unverified", ["Unchecked", "Unchecked"])
    fields[0].fill(records[0])
    compare("partial", ["Match", "Unchecked"])
    fields[1].fill(records[1])
    loc("#source").select_option("practice")
    compare("rehearsal", ["Rehearsal match"] * 2)
    loc("#source").select_option("trusted")
    compare("matched", ["Match"] * 2)
    for wrong in (0, 1):
        fields[wrong].fill(records[3])
        labels = ["Match"] * 2
        labels[wrong] = "Mismatch"
        compare("mismatch", labels)
        fields[1].fill("")
        fields[0].fill("")
        compare("pending", ["Unchecked"] * 2)
        for index in (0, 3):
            loc("#index").fill(str(index))
            fields[0].fill(records[index])
            compare("pending", ["Match", "Unchecked"], index)
        loc("#index").fill("0")
        fields[0].fill(records[0])
        fields[1].fill(records[1])
        loc("#source").select_option("practice")
        compare("pending", ["Rehearsal match"] * 2)
        loc("#source").select_option("trusted")
        compare("matched", ["Match"] * 2)
    # A failed single reference may be corrected with one independently trusted
    # address. It must stay partial and must not imply a checked second row.
    fields[1].fill("")
    fields[0].fill(records[3])
    compare("mismatch", ["Mismatch", "Unchecked"], single=True)
    fields[0].fill("")
    compare("pending", ["Unchecked", "Unchecked"], single=True)
    fields[0].fill(records[0])
    loc("#source").select_option("practice")
    compare("pending", ["Rehearsal match", "Unchecked"], single=True)
    loc("#source").select_option("trusted")
    compare("partial", ["Match", "Unchecked"], single=True)
    loc("#network").select_option("testnet")
    assert cells.count() == actions.count() == summary.count() == 0
    assert pair_help == {not first}
    result["flows"].append(
        dict(
            edition=edition,
            view=flow,
            states=dict(counts),
            pair_retry_explained=pair_help.pop(),
            edits_cleared_rows_and_actions=True,
            single_retry_partial=True,
            both_wrong_slots_blocked=True,
            corrected_pair_restored_actions=True,
        )
    )
    page.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=chromium(), headless=True)
    result["chromium"] = browser.version
    watch(browser)
    for ed in ("expert", "workbench"):
        for view in ("restore", "explore"):
            check(browser, ed, view)
    browser.close()
assert not result["unexpected_events"]
print(json.dumps(result, indent=2))
