"""In-memory, fixed public all-zero BIP39 fixtures only. Never write a QR file."""

import hashlib
import io
import json
from importlib.metadata import version

import segno
from playwright.sync_api import sync_playwright
from verify_release import checked_root, chromium

root = checked_root() / "release"
url = "https://localhost/"
out = dict(
    playwright=version("playwright"),
    segno=version("segno"),
    checks=[],
    errors=[],
    extra=[],
)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=chromium(), headless=True)
    out["chromium"] = b.version
    for edition in ["workbench", "expert"]:
        doc = (root / (edition + ".html")).read_bytes()
        for bits, final, idx in [(128, "about", 3), (256, "art", 102)]:
            for mode in ["standard", "compact"]:
                count = bits * 3 // 32
                target = "abandon " * (count - 1) + final
                standard = mode == "standard"
                payload = (
                    ("0000" * (count - 1) + f"{idx:04d}")
                    if standard
                    else bytes(bits // 8)
                )
                buf = io.BytesIO()
                segno.make_qr(
                    payload,
                    mode="numeric" if standard else "byte",
                    error="L",
                    boost_error=False,
                ).save(buf, kind="png", scale=8, border=4)
                ctx = b.new_context(
                    offline=True, accept_downloads=False, service_workers="block"
                )
                p = ctx.new_page()

                def route(r):
                    if r.request.url == url:
                        r.fulfill(body=doc, content_type="text/html")
                    else:
                        out["extra"].append(r.request.resource_type)
                        r.abort()

                p.route("**/*", route)
                p.on("pageerror", lambda e: out["errors"].append(type(e).__name__))
                p.set_default_timeout(5500)
                p.goto(url)
                p.click("#restore")
                p.fill("#words", "public test")
                p.get_by_role("button", name="Read QR code", exact=True).click()
                modal = p.locator("#qr-modal")
                modal.locator("select").select_option(mode)
                modal.locator("input[type=file]").set_input_files(
                    dict(name="public.png", mimeType="image/png", buffer=buf.getvalue())
                )
                action = modal.get_by_role(
                    "button",
                    name="Replace input with scanned words"
                    if standard
                    else "Use bytes as entropy and replace input",
                    exact=True,
                )
                action.wait_for()
                reminder = (
                    "two trusted full addresses"
                    if "UI review R2.2" in p.locator("body").inner_text()
                    else "a trusted full address"
                )
                assert reminder in modal.inner_text()
                assert p.input_value("#words") == "public test"
                action.click()
                assert p.input_value("#words") == target
                p.check("#empty")
                p.click("#derive")
                p.locator(".address strong").first.wait_for()
                assert "identity unverified" in p.locator("main").inner_text()
                out["checks"].append(
                    dict(
                        edition=edition,
                        file_sha256=hashlib.sha256(doc).hexdigest(),
                        bits=bits,
                        mode=mode,
                        word_count=count,
                        prompt=reminder,
                        prior_input_unchanged_until_confirmation=True,
                        words_match=True,
                        identity="unverified",
                    )
                )
                ctx.close()
    b.close()
assert len(out["checks"]) == 8 and not out["errors"] and not out["extra"]
print(json.dumps(out, indent=2))
