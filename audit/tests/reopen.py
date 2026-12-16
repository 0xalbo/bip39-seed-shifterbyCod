"""Round 3 public examples. Reopen with a fresh browser context and verify public descriptors with embit."""

import hashlib
import json
import re
from importlib.metadata import version

from embit import base58
from embit.descriptor import Descriptor
from embit.descriptor.checksum import checksum
from playwright.sync_api import sync_playwright
from verify_release import checked_root, chromium

root = checked_root() / "release"
report = {
    "playwright": version("playwright"),
    "embit": version("embit"),
    "other_requests": [],
    "errors": [],
    "rows": [],
    "legacy_demo": {},
    "files": {},
}
url = "https://localhost/"
bip84 = [
    "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
    "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g",
]
# SHA-256 of the published BIP84 account payload without its four version bytes.
ACCOUNT_DIGEST = "09872f69c4d1959c23e674d104f6bcb8ed99f692fa0bf9dae1c247279748e0fb"


def fresh(name):
    path = root / (name + ".html")
    data = path.read_bytes()
    report["files"][name] = hashlib.sha256(data).hexdigest()
    p = b.new_page(offline=True, service_workers="block", accept_downloads=False)

    def route(r):
        if r.request.url == url:
            r.fulfill(body=data, content_type="text/html")
        else:
            report["other_requests"].append(r.request.resource_type)
            r.abort()

    p.route("**/*", route)
    p.on("pageerror", lambda e: report["errors"].append(type(e).__name__))
    p.set_default_timeout(8000)
    p.goto(url)
    return p


def derive(p, action):
    p.get_by_role("button", name=action, exact=True).click()
    cells = p.locator(".address strong")
    cells.first.wait_for()
    return cells.all_inner_texts()


with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, executable_path=chromium())
    report["chromium"] = b.version
    for ed in ["workbench", "expert"]:
        p = fresh(ed)
        p.get_by_text("Legacy tools", exact=True).click()
        p.get_by_role("button", name="Reveal result", exact=True).click()
        body = p.locator("main").inner_text()
        assert (
            body.count("abandon · 1") == 11
            and "about · 4" in body
            and "identity unverified" in body
        )
        report["legacy_demo"][ed] = (
            "public example restores expected BIP84 words, identity unverified"
        )
        p.close()
        for script in ["84", "44", "49", "86"]:
            p = fresh(ed)
            p.click("#restore")
            p.check("#empty")
            p.select_option("#script", script)
            result = derive(p, "Verify backup")
            assert len(result) == 2
            p.get_by_text("Watch-only exports", exact=True).click()
            body = p.locator("main").inner_text()
            lines = body.splitlines()
            desc = [x for x in lines if re.match(r"^(wpkh|pkh|sh|tr)\(", x)]
            xpub = next(x for x in lines if x.startswith("xpub"))
            assert len(desc) == 2
            if script == "84":
                assert result == bip84
                assert (
                    hashlib.sha256(base58.decode_check(xpub)[4:]).hexdigest()
                    == ACCOUNT_DIGEST
                )
            p.close()
            for branch, record in enumerate(desc):
                text, suffix = record.split("#")
                assert checksum(text) == suffix
                d = Descriptor.from_string(text)
                expect = [d.derive(i).address() for i in range(2)]
                if branch == 0:
                    assert expect == result
                if branch == 1 and script == "84":
                    assert expect[0] == "bc1q8c6fshw2dlwun7ekn9qwf37cu2rn755upcp6el"
                w = fresh("watch-only")
                w.fill("#xpub", record)
                w.select_option("#script", script)
                w.select_option("#change", str(branch))
                w.select_option("#count", "2")
                got = derive(w, "Explore addresses")
                assert got == expect
                w.close()
                report["rows"].append(
                    dict(
                        edition=ed,
                        script=script,
                        branch=branch,
                        descriptor_sha256=hashlib.sha256(record.encode()).hexdigest(),
                        checksum=suffix,
                        addresses_compared=len(expect),
                        matched=True,
                    )
                )
    b.close()
assert (
    len(report["rows"]) == 16 and not report["other_requests"] and not report["errors"]
)
print(json.dumps(report, indent=2))
