"""Ordinary public demo inputs. Reproduce known observations, including warnings.
No signing, unlock, reveal, transaction, clipboard, camera or download action.
"""

import hashlib
import json
import re
from importlib.metadata import version

from playwright.sync_api import sync_playwright
from verify_release import ROOT, checked_root, chromium

root = checked_root()
review = root != ROOT
url = "https://localhost/"
ref = [
    "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
    "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g",
]
guide = (root / "START-HERE.txt").read_text("utf-8")
results = {
    "playwright": version("playwright"),
    "target": "R2.2" if review else "2.5.0 PC",
    "files": {},
    "explicit_no_sign": "Never sign or submit a transaction" in guide,
}
assert results["explicit_no_sign"] == review


def inspect_recovery(page, log):
    def screen(locator):
        page.goto(url)
        page.locator(locator).click()

    def text():
        return page.locator("main").inner_text()

    def compare():
        page.click("#derive")
        cells = page.locator(".address strong")
        cells.first.wait_for()
        return cells.all_inner_texts()

    screen("#restore")
    page.check("#empty")
    assert compare() == ref and "identity unverified" in text()
    log["no_reference"] = "identity unverified"
    page.select_option("#source", "trusted")
    page.fill("#reference", ref[0])
    one = (
        "One reference checked and matched"
        if review
        else "Full reference match at the selected path(s)"
    )
    two = "The first two addresses match" if review else one
    assert compare() == ref and one in text()
    if review:
        assert not page.locator("p.success").count()
    log["one_reference"] = one
    page.fill("#reference2", ref[1])
    assert compare() == ref and two in text()
    log["two_references"] = two
    page.select_option("#count", "5")
    assert len(compare()) == 5 and two in text()
    log["additional_rows_labelled_unchecked"] = "Other rows are unchecked" in text()
    assert log["additional_rows_labelled_unchecked"] == review
    page.select_option("#count", "2")
    page.fill("#reference2", ref[0])
    assert compare() == ref and "Full address mismatch" in text()
    page.get_by_text("Watch-only exports", exact=True).click()
    log["mismatch_shown"] = True
    for label in ["Save public CSV", "Reveal words"]:
        button = page.get_by_role("button", name=label, exact=True)
        assert button.is_visible() and button.is_enabled()
        log[label] = "visible and enabled after mismatch, not activated"
    page.fill("#reference2", ref[1])
    page.select_option("#source", "practice")
    assert compare() == ref and "Rehearsal match only" in text()
    log["practice"] = "rehearsal only"
    page.fill("#reference", "")
    page.fill("#reference2", "")
    page.uncheck("#empty")

    def normalized_result(value):
        page.fill("#pass", value)
        assert page.locator(".address strong").count() == 0
        return compare()

    a = normalized_result("caf\u00e9")
    assert a == normalized_result("cafe\u0301")
    assert a != normalized_result("caf\u00e9 ")
    log["normalization"] = (
        "NFKD equivalents agree, trailing space changes result, edits clear rows"
    )
    screen("#create")
    page.locator("main input[type=checkbox]").check()
    page.get_by_role("button", name="Start private session").click()
    log["default_count"] = page.input_value("#count")
    assert log["default_count"] == ("2" if review else "1")
    assert "1" in page.locator("#count option").all_inner_texts()
    log["one_available"] = True
    page.goto(url)
    page.get_by_text("Split backup", exact=True).click()
    page.click("#drill")
    log["original_size_default"] = page.input_value("#threshold")
    assert log["original_size_default"] == ("" if review else "2")
    assert page.input_value("#profile") == ""
    if review:
        page.click("#combine")
        page.get_by_text(
            "Choose the recorded set size before recovery.", exact=False
        ).first.wait_for()
    for i in ["2", "3"]:
        page.select_option("#threshold", i)
        assert page.input_value("#threshold") == i
    screen("#walletLab")
    log["sign_invitation"] = "Review and sign the example offline" in text()
    assert log["sign_invitation"]
    page.get_by_text("Seed words", exact=True).first.click()
    message = (
        "Equivalent spellings can open the same wallet"
        if review
        else "Every passphrase selects a different wallet"
    )
    assert message in text()
    page.fill("#passphrase", "sample")
    assert message in text()
    log["initial_and_reset_guidance"] = message


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=chromium(), headless=True)
    results["chromium"] = browser.version
    for name in [
        "index.html",
        "release/wallet-record.html",
        "release/recovery-card.html",
        "release/workbench.html",
        "release/expert.html",
        "release/watch-only.html",
    ]:
        doc = (root / name).read_bytes()
        log = results["files"][name] = {
            "sha256": hashlib.sha256(doc).hexdigest(),
            "errors": [],
            "requests": [],
        }
        p = browser.new_page(
            offline=True, accept_downloads=False, service_workers="block"
        )

        def route(r):
            if r.request.url == url:
                r.fulfill(body=doc, content_type="text/html")
            else:
                log["requests"].append(r.request.resource_type)
                r.abort()

        p.route("**/*", route)
        p.on("pageerror", lambda e: log["errors"].append(type(e).__name__))
        p.set_default_timeout(8000)
        p.goto(url)
        for width in [360, 1280]:
            p.set_viewport_size(dict(width=width, height=820))
            overflow = p.evaluate(
                "Math.max(0,document.documentElement.scrollWidth-innerWidth)"
            )
            log[str(width) + "_home_overflow_px"] = overflow
            assert overflow == 0
        if "record" in name or "card" in name:
            if "record" in name:
                log["dedicated_labels"] = (
                    "Set label · threshold and original set size"
                    in p.locator("main").inner_text()
                )
                assert log["dedicated_labels"] == review
            for paper in ["A4", "Letter"]:
                pdf = p.pdf(format=paper, print_background=False)
                log[paper + "_print_pages"] = len(re.findall(rb"/Type\s*/Page\b", pdf))
                assert log[paper + "_print_pages"] == 1
        elif name == "index.html":
            log["simulation_disclosed_on_tile"] = (
                "simulated only" in p.locator("#signing").inner_text()
            )
            assert log["simulation_disclosed_on_tile"] == review
        else:
            p.click("#hide")
            log["password_free_resume_disclosed"] = (
                "Anyone can resume without a password"
                in p.locator("dialog[open]").inner_text()
            )
            assert log["password_free_resume_disclosed"] == review
            if "watch-only" not in name:
                log["two_address_creation_prompt"] = (
                    b"Record two full addresses and their exact paths privately" in doc
                )
                assert log["two_address_creation_prompt"] == review
                inspect_recovery(p, log)
        assert not log["requests"] and not log["errors"]
        p.close()
    browser.close()
print(json.dumps(results, indent=2))
