"""Original PC public views only. Collect counts, never names, input values or page text."""

import json
from collections import Counter
from hashlib import sha256
from importlib.metadata import version

from playwright.sync_api import sync_playwright
from verify_release import ROOT, checked_root, chromium

root = checked_root()
if root != ROOT:
    raise ValueError("This check applies only to the original PC checkout")

URL = "https://localhost/"
roles = {
    "button",
    "link",
    "checkbox",
    "textbox",
    "combobox",
    "spinbutton",
    "radio",
    "switch",
    "DisclosureTriangle",
    "searchbox",
    "slider",
    "listbox",
}
report = {
    "target": "2.5.0 PC",
    "playwright": version("playwright"),
    "height_css_px": 800,
    "files": {},
    "page_errors": [],
    "other_requests": [],
}


def inspect(page, cdp):
    overflow = {}
    for width in (320, 360, 400):
        page.set_viewport_size({"width": width, "height": 800})
        overflow[width] = page.evaluate(
            "Math.max(0, document.documentElement.scrollWidth - innerWidth)"
        )
    # Count exposed AX nodes. A nonempty computed name can still be misleading.
    page.set_viewport_size({"width": 320, "height": 800})
    nodes = cdp.send("Accessibility.getFullAXTree")["nodes"]
    counts, missing = Counter(), Counter()
    for node in nodes:
        role = node.get("role", {}).get("value")
        if role in roles and not node["ignored"]:
            counts[role] += 1
            if not node.get("name", {}).get("value", "").strip():
                missing[role] += 1
    assert counts
    return {
        "document_overflow_css_px": overflow,
        "exposed_roles_320": dict(sorted(counts.items())),
        "unnamed_roles_320": dict(sorted(missing.items())),
        "h1_count_320": page.locator("h1:visible").count(),
    }


def tab_to(page, target):
    for step in range(1, 31):
        page.keyboard.press("Tab")
        if page.locator(target + ":focus").count():
            return step
    return None


with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=chromium(),
        headless=True,
        args=["--disable-background-networking"],
    )
    report["chromium"] = browser.version
    for path in (
        "index.html",
        "release/watch-only.html",
        "release/workbench.html",
        "release/expert.html",
    ):
        doc = (root / path).read_bytes()
        record = report["files"][path] = {"sha256": sha256(doc).hexdigest()}
        ctx = browser.new_context(
            offline=True,
            accept_downloads=False,
            service_workers="block",
            viewport={"width": 320, "height": 800},
        )

        def route(r):
            if r.request.url == URL and r.request.is_navigation_request():
                r.fulfill(body=doc, content_type="text/html")
            else:
                report["other_requests"].append(r.request.resource_type)
                r.abort()

        ctx.route("**/*", route)
        p = ctx.new_page()
        p.on("pageerror", lambda e: report["page_errors"].append(type(e).__name__))
        p.set_default_timeout(8000)
        cdp = ctx.new_cdp_session(p)
        cdp.send("Accessibility.enable")
        p.goto(URL)
        record["home"] = inspect(p, cdp)
        if path == "index.html":
            record["tabs_to_first_edition"] = tab_to(p, "a.edition")
        elif path != "release/watch-only.html":
            record["tabs_to_restore"] = tab_to(p, "#restore")
            assert record["tabs_to_restore"]
            p.keyboard.press("Enter")
            p.locator("#inputMode").wait_for()
            record["focus_on_restore_h1"] = p.locator("main h1:focus").count() == 1
            record["restore"] = inspect(p, cdp)
            record["tabs_from_heading_to_format"] = tab_to(p, "#inputMode")
            p.go_back()
            p.locator("#restore").wait_for()
            record["back_returns_home"] = p.locator("#restore").is_visible()
            record["back_focus_restored_to_trigger"] = (
                p.locator("#restore:focus").count() == 1
            )
            record["back_focus_on_body"] = p.evaluate(
                "document.activeElement === document.body"
            )
            record["tabs_from_back_to_restore"] = tab_to(p, "#restore")
        ctx.close()
    browser.close()

assert not report["other_requests"] and not report["page_errors"]
print(json.dumps(report, indent=2))
