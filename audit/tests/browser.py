"""Read-only public-demo lifecycle checks, no signing, no device access."""

import base64
import hashlib
import json
import re
from importlib.metadata import version

from playwright.sync_api import sync_playwright
from verify_release import checked_root, chromium

root = checked_root()
out = {
    "playwright": version("playwright"),
    "method": "chromium headless, offline intercepted https://localhost/, virtual timer, input marker only",
    "html": {},
}
marker = "public lifecycle test marker"
targets = [root / "index.html", *sorted((root / "release").glob("*.html"))]
assert len(targets) == 6
for path in targets:
    text = path.read_text("utf-8")
    (csp,) = re.findall(
        r'<meta http-equiv="Content-Security-Policy" content="(.*?)"', text
    )
    records = out["html"][path.name] = {
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "verified": [],
    }
    for name, block in re.findall(r"<(script|style)(?: [^>]+)?>(.*?)</\1>", text, re.S):
        digest = base64.b64encode(hashlib.sha256(block.encode()).digest()).decode()
        assert f"{name}-src 'sha256-{digest}'" in csp
        records["verified"].append(name + " digest " + digest)
    for directive in ("base-uri", "default-src", "form-action", "connect-src"):
        assert directive + " 'none'" in csp
    records["verified"].append(
        "base-uri, default-src, form-action, connect-src set to none"
    )
    patterns = [
        r"\bfetch\s*\(",
        r"\bXMLHttpRequest\b",
        r"\bWebSocket\b",
        r"\bEventSource\b",
        "sendBeacon",
        "localStorage",
        "sessionStorage",
        "indexedDB",
        r"document\.cookie",
        "serviceWorker",
        r"clipboard\.write",
        r"getUserMedia\(",
        r"window\.print",
        r"\.download=",
        r"\.innerHTML",
    ]
    records["literal_counts"] = {
        pattern: len(re.findall(pattern, text)) for pattern in patterns
    }

with sync_playwright() as pw:
    browser = pw.chromium.launch(
        headless=True,
        executable_path=chromium(),
        args=["--disable-background-networking"],
    )
    out["chromium"] = browser.version
    for edition in ("expert", "workbench", "watch-only"):
        path = root / "release" / (edition + ".html")
        ctx = browser.new_context(
            offline=True, accept_downloads=False, service_workers="block"
        )
        URL = "https://localhost/"
        unhandled = []

        def route_handler(route):
            if route.request.url == URL and route.request.is_navigation_request():
                route.fulfill(path=str(path))
            else:
                unhandled.append(route.request.resource_type)
                route.abort()

        ctx.route("**/*", route_handler)
        page = ctx.new_page()
        page.set_default_timeout(8000)
        errors = []
        page.on("pageerror", lambda e: errors.append(e.name))
        page.clock.install()
        page.goto(URL)
        result = out["html"][path.name]
        checked = result["verified"]
        loc = page.locator

        def prepare():
            if edition != "watch-only":
                loc("#restore").click()
            field = loc("#xpub" if edition == "watch-only" else "#reference")
            field.fill(marker)
            return field

        def confirm_clear():
            assert marker not in loc("input,textarea").evaluate_all(
                "els => els.map(el=>el.value)"
            )
            assert not loc("dialog[open]").count()

        field = prepare()
        loc("#hide").click()
        assert field.is_hidden() and loc("dialog[open]").is_visible()
        page.get_by_role("button", name="Resume", exact=True).click()
        assert field.is_visible() and field.input_value() == marker
        checked.append("ordinary Hide now then Resume retains marker")
        loc("#clear").click()
        confirm_clear()
        checked.append("Clear session removes input marker")
        field = prepare()
        page.emulate_media(media="print")
        assert field.is_hidden()
        page.emulate_media(media="screen")
        assert field.is_visible()
        checked.append("print CSS hides ordinary input")
        page.clock.fast_forward(595000)
        assert field.is_visible()
        page.clock.fast_forward(10000)
        assert field.is_hidden() and loc("dialog[open]").is_visible()
        page.clock.fast_forward(300000)
        confirm_clear()
        assert "Session expired" in loc("body").inner_text()
        checked.append(
            "virtual time visible near 595s, masked near 605s, marker cleared near 905s"
        )
        if edition != "watch-only":
            prepare()
            page.get_by_role("button", name="Read QR code", exact=True).click()
            assert loc("#qr-modal").is_visible()
            page.get_by_role("button", name="Close", exact=True).click()
            assert not loc("#qr-modal").count()
            checked.append("QR scan dialog opens and closes without enabling camera")
            loc("#clear").click()
            for key in ("Escape", "Hide now"):
                loc("#walletLab").click()
                assert loc("#leaveLab").is_visible()
                if key == "Escape":
                    page.keyboard.press("Escape")
                else:
                    loc("#hide").click()
                page.get_by_role("button", name="Resume", exact=True).click()
                assert not loc("#leaveLab").count() and loc("#walletLab").is_visible()
                checked.append("Wallet Lab menu exited via " + key + " and Resume")
            page.goto("about:blank")
            page.goto(URL + "#send-offline")
            result["fresh_send_offline_heading"] = loc("h1").first.inner_text()
        result["other_routed_requests"] = unhandled
        result["page_errors"] = errors
        assert not errors and not unhandled
        ctx.close()
    browser.close()
print(json.dumps(out, indent=2))
