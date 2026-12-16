"""Safe C01 and A07 checks. Run with python -B review_focus.py PATH_TO_DEV_CLONE.
Inspect the pinned developer builder before running. Uses no external requests or devices.
"""

from hashlib import sha256
from importlib.metadata import version
import json

from playwright.sync_api import sync_playwright

from review_fixture import EXPECTED, candidate
from verify_release import chromium

URL = "https://localhost/"
MARKER = "public-navigation-marker"
pages = candidate()
manifest = "".join(
    f"{sha256(pages[n]).hexdigest()}  {n}\n" for n in sorted(pages)
).encode()
MANIFEST = sha256(manifest).hexdigest()
(REV,) = [rev for rev, digest in EXPECTED.items() if digest == MANIFEST]
report = {
    "developer_commit": REV,
    "fixture_manifest_sha256": MANIFEST,
    "playwright": version("playwright"),
    "targets": {},
    "other_requests": [],
    "page_errors": [],
}


def fresh(browser, data, width, height, idle=False):
    ctx = browser.new_context(
        offline=True,
        service_workers="block",
        accept_downloads=False,
        viewport={"width": width, "height": height},
    )

    def intercept(route):
        req = route.request
        if req.url == URL and req.is_navigation_request() and req.method == "GET":
            route.fulfill(body=data, content_type="text/html")
        else:
            report["other_requests"].append(req.resource_type)
            route.abort()

    ctx.route("**/*", intercept)
    page = ctx.new_page()
    page.set_default_timeout(7000)
    page.on("pageerror", lambda e: report["page_errors"].append(type(e).__name__))
    if idle:
        page.clock.install()
    page.goto(URL)
    return page


def tab_to(page, selector):
    for i in range(1, 32):
        page.keyboard.press("Tab")
        if page.locator(selector + ":focus").count():
            return i
    raise AssertionError("Tab target not reached")


def absent(page):
    return page.evaluate(
        """m => ![...document.querySelectorAll('input,textarea')].some(
        e => e.value.includes(m))""",
        MARKER,
    )


def focus_state(page, selector):
    page.wait_for_timeout(400)  # let the native scroll settle
    return page.locator(selector).evaluate("""async el => {
        await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
        const box = el.getBoundingClientRect(), style = getComputedStyle(el);
        const center = document.elementFromPoint((box.left+box.right)/2, (box.top+box.bottom)/2);
        return {
          focused: document.activeElement === el,
          focus_visible: el.matches(':focus-visible'),
          outline_px: parseFloat(style.outlineWidth),
          box_in_viewport: box.left>=0 && box.right<=innerWidth && box.top>=0 && box.bottom<=innerHeight,
          clipped_below_css_px: Math.ceil(Math.max(0,box.bottom-innerHeight)),
          clipped_above_css_px: Math.ceil(Math.max(0,-box.top)),
          center_hit: !!center && el.contains(center)
        };
    }""")


def navigation(browser, data, width, height):
    p = fresh(browser, data, width, height)
    results = {"tabs_home_to_restore": tab_to(p, "#restore")}
    p.keyboard.press("Enter")
    p.locator("#inputMode").wait_for()
    results["restore_heading_focused"] = bool(p.locator("main h1:focus").count())
    results["tabs_to_format"] = tab_to(p, "#inputMode")
    results["tabs_format_to_first_reference"] = tab_to(p, "#reference")
    p.keyboard.type(MARKER)
    old = p.locator("#reference").element_handle()
    assert old.evaluate("(e,m)=>e.value===m", MARKER)
    p.go_back()
    p.locator("#restore").wait_for()
    results["back_trigger"] = focus_state(p, "#restore")
    results["back_old_reference_detached_empty"] = old.evaluate(
        "e=>!e.isConnected && !e.value"
    )
    old.dispose()
    results["back_marker_absent"] = absent(p)
    cdp = p.context.new_cdp_session(p)
    ax = cdp.send("Accessibility.getFullAXTree")["nodes"]
    results["back_ax_named_restore_button_focused"] = any(
        not n["ignored"]
        and n["role"]["value"] == "button"
        and n.get("name", {}).get("value", "").startswith("Restore & verify")
        and any(
            x["name"] == "focused" and x["value"]["value"]
            for x in n.get("properties", [])
        )
        for n in ax
    )
    cdp.detach()
    p.keyboard.press("Tab")
    results["next_tab_split"] = focus_state(p, "#split")
    p.go_forward()
    p.locator("#reference").wait_for()
    results["forward_heading_focused"] = bool(p.locator("main h1:focus").count())
    results["forward_marker_absent"] = absent(p)
    p.context.close()
    return results


def session(browser, data, watch):
    p = fresh(browser, data, 320, 800, idle=True)
    s = {}
    header = p.locator(".strip .risk").inner_text()
    s["header_resumable"] = "Anyone can resume" in header
    if not watch:
        s["header_lab_exit"] = "Hide now exits Wallet Lab" in header

    def enter():
        if not watch:
            p.locator("#restore").click()
        field = p.locator("#xpub" if watch else "#reference")
        field.fill(MARKER)
        assert field.input_value() == MARKER
        return field

    def mask(key):
        if key == "hide":
            p.locator("#hide").click()
        else:
            p.keyboard.press("Escape")

    d = p.locator("dialog[open]")

    def resume():
        d.get_by_role("button", name="Resume", exact=True).click()

    for key in ("hide", "escape"):
        field = enter()
        mask(key)
        info = d.inner_text()
        row = s[key] = {
            "field_masked": field.is_hidden(),
            "password_free_disclosure": "Anyone can resume without a password" in info,
            "clear_advice": "Clear session before leaving" in info,
        }
        resume()
        row["marker_resumed"] = field.is_visible() and field.input_value() == MARKER
        p.locator("#clear").click()
        row["marker_absent_after_clear"] = absent(p)
    field = enter()
    # Headless tabs remain visible. Invoke only the handler with a synthetic
    # visibility change. Do not infer genuine OS or browser background behavior.
    for hidden in (True, False):
        p.evaluate(
            """hide => {
            if (hide) Object.defineProperty(document, 'hidden', {configurable:true, value:true});
            else delete document.hidden;
            document.dispatchEvent(new Event('visibilitychange'));
        }""",
            hidden,
        )
        if hidden:
            s["synthetic_background_masked"] = field.is_hidden()
        else:
            s["synthetic_foreground_auto_return"] = (
                field.is_visible() and field.input_value() == MARKER and not d.count()
            )
    p.locator("#hide").click()
    d.get_by_role("button", name="Clear session", exact=True).click()
    s["dialog_clear_marker_absent"] = absent(p) and not d.count()
    if not watch:
        for key in ("hide", "escape"):
            p.locator("#walletLab").click()
            p.locator("#leaveLab").wait_for()
            mask(key)
            resume()
            s["lab_menu_" + key + "_returns_home"] = (
                p.locator("#walletLab").is_visible()
                and not p.locator("#leaveLab").count()
            )
    field = enter()
    p.clock.fast_forward(595000)
    s["virtual_595s_visible"] = field.is_visible()
    p.clock.fast_forward(10000)
    s["virtual_605s_masked"] = field.is_hidden() and d.is_visible()
    p.clock.fast_forward(300000)
    s["virtual_905s_expired_marker_absent"] = (
        "Session expired" in p.locator("body").inner_text()
        and absent(p)
        and not d.count()
    )
    p.context.close()
    return s


guide = " ".join(pages["START-HERE.txt"].decode().split())
report["guide"] = {
    key: phrase in guide
    for key, phrase in {
        "ordinary_resume": "Anyone can resume without a password. Ordinary inputs can reappear.",
        "lab_exit": "Manually hiding or leaving Wallet Lab clears its draft immediately.",
        "tab_switch": "Drafts reappear automatically. Software accounts can stay unlocked.",
        "idle": "The screen hides after 10 idle minutes. Unsaved work clears after 15 idle minutes.",
        "clear_limit": "cannot guarantee that all copies are erased.",
    }.items()
}
with sync_playwright() as pw:
    binary = chromium()
    b = pw.chromium.launch(
        headless=True, executable_path=binary, args=["--disable-background-networking"]
    )
    report["chromium"] = b.version
    for edition in ("expert", "workbench", "watch-only"):
        data = pages["release/" + edition + ".html"]
        r = report["targets"][edition] = {"sha256": sha256(data).hexdigest()}
        if edition != "watch-only":
            r["C01"] = {
                f"{w}x{h}": navigation(b, data, w, h)
                for w, h in ((320, 800), (1280, 800), (320, 568))
            }
        r["A07"] = session(b, data, edition == "watch-only")
    b.close()
assert not report["page_errors"] and not report["other_requests"]
print(json.dumps(report, indent=2))

assert all(report["guide"].values())
for result in report["targets"].values():
    for key, value in result["A07"].items():
        assert all(value.values()) if isinstance(value, dict) else value
    for row in result.get("C01", {}).values():
        assert row["restore_heading_focused"] and row["tabs_to_format"] == 1
        assert row["back_ax_named_restore_button_focused"]
        assert row["back_old_reference_detached_empty"] and row["back_marker_absent"]
        assert row["forward_heading_focused"] and row["forward_marker_absent"]
        assert row["back_trigger"]["box_in_viewport"]
        for target in ("back_trigger", "next_tab_split"):
            state = row[target]
            assert state["focused"] and state["focus_visible"]
            assert state["center_hit"] and state["outline_px"] > 0
