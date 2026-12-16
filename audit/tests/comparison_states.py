"""Additional baseline characterization for A03 and B02 using two public references.
Observe button state without activating either export or disclosure.
"""

import json
from hashlib import sha256
from importlib.metadata import version

from playwright.sync_api import sync_playwright
from verify_release import ROOT, checked_root, chromium

root = checked_root()
if root != ROOT:
    raise SystemExit("Run against the original 2.5.0 PC distribution only.")
# Two public receive addresses in the BIP84 specification.
references = [
    "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
    "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g",
]
url = "https://localhost/"
results = {
    "playwright": version("playwright"),
    "observations": [],
    "errors": [],
    "extra_requests": [],
}


def observe(browser, edition, slot):
    data = (root / "release" / (edition + ".html")).read_bytes()
    page = browser.new_page(
        offline=True, accept_downloads=False, service_workers="block"
    )
    page.set_default_timeout(8000)

    def route(r):
        if r.request.url == url:
            r.fulfill(body=data, content_type="text/html")
        else:
            results["extra_requests"].append(r.request.resource_type)
            r.abort()

    page.route("**/*", route)
    page.on("pageerror", lambda e: results["errors"].append(type(e).__name__))
    page.goto(url)
    page.click("#restore")
    page.check("#empty")
    page.select_option("#source", "trusted")
    fields = ["#reference", "#reference2"]
    for i, selector in enumerate(fields):
        page.fill(selector, references[1 - i if i == slot else i])
    cells = page.locator(".address strong")

    def compare():
        page.click("#derive")
        cells.first.wait_for()
        assert cells.all_inner_texts() == references
        return page.locator("main").inner_text()

    assert "Full address mismatch" in compare()
    page.get_by_text("Watch-only exports", exact=True).click()

    def available(name):
        button = page.get_by_role("button", name=name, exact=True)
        return button.is_visible() and button.is_enabled()

    assert available("Save public CSV") and available("Reveal words")
    page.fill(fields[slot], references[slot])
    assert cells.count() == 0
    assert "Full address mismatch" not in page.locator("main").inner_text()
    assert not available("Save public CSV") and not available("Reveal words")
    assert "Full reference match at the selected path(s)" in compare()
    results["observations"].append(
        dict(
            edition=edition,
            sha256=sha256(data).hexdigest(),
            incorrect_reference=slot + 1,
            mismatch_warning=True,
            csv_and_reveal_available=True,
            edit_removed_rows_and_actions=True,
            corrected_pair_matched=True,
        )
    )
    page.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=chromium(), headless=True)
    results["chromium"] = browser.version
    for edition in ["workbench", "expert"]:
        for slot in range(2):
            observe(browser, edition, slot)
    browser.close()
assert not results["extra_requests"] and not results["errors"]
print(json.dumps(results, indent=2))
