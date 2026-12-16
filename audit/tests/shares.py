"""Fixed public all-zero examples only. The imported test shares and codes remain in memory."""

import hashlib
import itertools
import json
from importlib.metadata import version

from playwright.sync_api import sync_playwright
from shamir_mnemonic import generate_mnemonics
from verify_release import checked_root, chromium

root = checked_root() / "release"
url = "https://localhost/"
report = {
    "playwright": version("playwright"),
    "shamir-mnemonic": version("shamir-mnemonic"),
    "checks": [],
    "errors": [],
    "extra": [],
}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=chromium(), headless=True)
    report["chromium"] = b.version
    for size in [2, 3]:
        for length in [16, 32]:
            (fixtures,) = generate_mnemonics(
                1, [(2, size)], bytes(length), extendable=True, iteration_exponent=1
            )
            expected = (
                ("abandon " * 11 + "about")
                if length == 16
                else ("abandon " * 23 + "art")
            )
            for ed in ["workbench", "expert"]:
                doc = (root / (ed + ".html")).read_bytes()
                for x, y in itertools.combinations(range(size), 2):
                    p = b.new_page(
                        offline=True, accept_downloads=False, service_workers="block"
                    )

                    def route(r):
                        if r.request.url == url:
                            r.fulfill(body=doc, content_type="text/html")
                        else:
                            report["extra"].append(r.request.resource_type)
                            r.abort()

                    p.route("**/*", route)
                    p.on(
                        "pageerror", lambda e: report["errors"].append(type(e).__name__)
                    )
                    p.set_default_timeout(6000)
                    p.goto(url)
                    p.get_by_text("Split backup", exact=True).click()
                    p.click("#drill")
                    p.select_option("#profile", index=1)
                    p.select_option("#threshold", str(size))
                    p.fill("#shareA", fixtures[x])
                    p.fill("#shareB", fixtures[y])
                    p.click("#combine")
                    p.locator("#words").wait_for()
                    assert p.input_value("#words") == expected
                    report["checks"].append(
                        dict(
                            bytes=length,
                            members=size,
                            pair=[x + 1, y + 1],
                            edition=ed,
                            sha256=hashlib.sha256(doc).hexdigest(),
                            restored_public_example=True,
                        )
                    )
                    p.close()
    b.close()
assert len(report["checks"]) == 16 and not report["errors"] and not report["extra"]
print(json.dumps(report, indent=2))
