"""Build 1 only. Separate a direct file attempt from offline link tests."""

import argparse
import json
import platform
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urldefrag

from playwright.sync_api import Error, sync_playwright
from experimental_1 import unpack
from review_fixture import check_policy
from verify_release import ROOT, chromium

base = "https://localhost/Seed%20Shifter%20PC/"
links = {
    "Watch only": "watch-only",
    "Expert": "expert",
    "Workbench": "workbench",
    "Recovery card": "recovery-card",
    "Wallet settings record": "wallet-record",
}


def direct(browser, root):
    context = browser.new_context(
        offline=True, service_workers="block", accept_downloads=False
    )
    page = context.new_page()
    page.set_default_timeout(8000)
    try:
        page.goto((root / "index.html").as_uri())
        assert page.get_by_role("link", name="Watch only", exact=True).is_visible()
        return "index opened"
    except Error as exc:
        if "ERR_BLOCKED_BY_ADMINISTRATOR" in str(exc):
            return "blocked by browser policy before startup (ERR_BLOCKED_BY_ADMINISTRATOR)"
        raise RuntimeError("Local startup failed for another reason") from None
    finally:
        context.close()


def follow(browser, pages):
    context = browser.new_context(
        offline=True, service_workers="block", accept_downloads=False
    )
    context.set_default_timeout(10000)
    extra = []
    targets = []

    def route(r):
        req = r.request
        key = req.url.removeprefix(base)
        if (
            req.url.startswith(base)
            and req.method == "GET"
            and req.resource_type == "document"
            and key.endswith(".html")
            and key in pages
        ):
            r.fulfill(body=pages[key], content_type="text/html; charset=utf-8")
        else:
            extra.append(req.resource_type)
            r.abort()

    context.route("**/*", route)
    page = context.new_page()
    for event in ("pageerror", "download", "popup", "websocket"):
        page.on(event, lambda _, evt=event: extra.append(evt))
    page.goto(base + "index.html")
    assert page.locator("a").count() == len(links)
    for label, name in links.items():
        key = f"release/{name}.html"
        link = page.get_by_role("link", name=label, exact=True)
        assert link.get_attribute("href") == key
        link.focus()
        page.keyboard.press("Enter")
        page.wait_for_url(base + key + "*")
        assert urldefrag(page.url).url == base + key
        if name in ("expert", "workbench"):
            page.locator("#restore").wait_for()
            assert page.locator("#restore").is_enabled()
        elif name == "watch-only":
            page.get_by_role("button", name="Load public BIP84 example").click()
            page.get_by_label("Address count").select_option(label="2")
            page.get_by_role("button", name="Explore addresses").click()
            cells = page.locator(".address strong")
            cells.nth(1).wait_for()
            # BIP84 public account-zero receive example, as in comparison_states.py.
            assert cells.all_inner_texts() == [
                "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu",
                "bc1qnjg0jd8228aq7egyzacy8cys3knf9xvrerkf9g",
            ]
            page.locator("#clear").click()
            assert cells.count() == 0 and not page.locator("#xpub").input_value()
        else:
            heading = (
                "Wallet settings"
                if name == "wallet-record"
                else "Recover the intended wallet"
            )
            assert page.get_by_role("heading", name=heading, exact=True).is_visible()
        targets.append(key)
        page.go_back()
        assert page.url == base + "index.html"
        assert page.locator("a").count() == len(links)
    context.close()
    assert not extra
    return {
        "links_opened_and_returned": targets,
        "watch_only_public_rows": 2,
        "watch_only_clear": True,
        "unexpected_events": extra,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("zip", type=Path)
    args = cli.parse_args()
    with TemporaryDirectory() as temp:
        root = Path(temp)
        pages, report = unpack(args.zip, root)
        for key, data in pages.items():
            if key.endswith(".html"):
                check_policy((ROOT / key).read_bytes(), data)
        note = " ".join((root / "EXPERIMENTAL.txt").read_text().split())
        guide = " ".join(pages["START-HERE.txt"].decode().split())
        launcher = pages["index.html"].decode()
        report["guidance"] = {
            "note_forbids_device_and_signing": "Do not connect a device, sign" in note,
            "note_refers_to_guide": "See START-HERE.txt" in note,
            "guide_directs_device_use": "Unlock only on the device" in guide,
            "guide_directs_signature_scan": "Choose Scan signature QR" in guide,
            "launcher_suggests_test_signing": "Sign on Sepolia only" in launcher,
            "launcher_version_and_flag_same_as_original": all(
                marker in text
                for marker in ('class="version">v2.5.0<', 'class="flag">Experimental<')
                for text in (
                    launcher,
                    (ROOT / "index.html").read_text(encoding="utf-8"),
                )
            ),
        }
        assert all(report["guidance"].values())
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=chromium(), headless=True)
            report.update(
                platform=platform.system(),
                playwright=version("playwright"),
                chromium=browser.version,
            )
            report["direct_file_index"] = direct(browser, root)
            report["offline_intercepted"] = follow(browser, pages)
            browser.close()
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
