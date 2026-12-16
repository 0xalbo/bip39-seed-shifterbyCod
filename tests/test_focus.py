"""C01. Exercise real history traversal with keyboard-only form interaction."""

from playwright.sync_api import expect

from offline_browser import CandidateBrowserCase, OfflineBrowserCase


EDITIONS = ("release/workbench.html", "release/expert.html")
MARKER = "disposable-navigation-check"


def tab_to(page, selector):
    for _ in range(20):
        page.keyboard.press("Tab")
        if page.locator(selector + ":focus").count():
            return
    raise AssertionError(f"Could not reach {selector} by Tab")


def enter_restore(page):
    tab_to(page, "#restore")
    page.keyboard.press("Enter")
    expect(page.locator("main h1")).to_be_focused()
    page.keyboard.press("Tab")
    expect(page.locator("#inputMode")).to_be_focused()


def focused_restore_in_ax_tree(page):
    # Browser accessibility exposure only. This cannot test spoken feedback.
    session = page.context.new_cdp_session(page)
    try:
        nodes = session.send("Accessibility.getFullAXTree")["nodes"]
        return any(
            node["role"]["value"] == "button"
            and node["name"]["value"].startswith("Restore & verify")
            and any(
                prop["name"] == "focused" and prop["value"]["value"]
                for prop in node.get("properties", [])
            )
            for node in nodes if not node["ignored"]
        )
    finally:
        session.detach()


class OriginalFocus(OfflineBrowserCase):
    def test_c01_back_loses_focus(self):
        self.page.set_viewport_size({"width": 320, "height": 800})
        for path in EDITIONS:
            with self.subTest(path=path):
                page = self.open_page(path)
                enter_restore(page)
                page.go_back()
                expect(page.locator("#restore")).to_be_visible()
                self.assertTrue(page.evaluate("document.activeElement === document.body"))


class CandidateFocus(CandidateBrowserCase):
    def test_c01_back_focus_and_forward_reset(self):
        for width in (320, 1280):
            self.page.set_viewport_size({"width": width, "height": 800})
            for path in EDITIONS:
                with self.subTest(width=width, path=path):
                    page = self.open_page(path)
                    enter_restore(page)
                    page.keyboard.press("Tab")
                    words = page.locator("#words")
                    expect(words).to_be_focused()
                    page.keyboard.press("Control+a")
                    page.keyboard.type(MARKER)
                    old = words.element_handle()
                    self.assertTrue(old.evaluate("(e, s) => e.value === s", MARKER))

                    page.go_back()
                    trigger = page.locator("#restore")
                    expect(trigger).to_be_focused()
                    expect(trigger).to_be_in_viewport(ratio=1)
                    self.assertTrue(trigger.evaluate("e => e.matches(':focus-visible')"))
                    self.assertTrue(focused_restore_in_ax_tree(page))
                    self.assertTrue(old.evaluate("e => !e.isConnected && e.value === ''"))
                    old.dispose()
                    page.keyboard.press("Tab")
                    expect(page.locator("#split")).to_be_focused()

                    page.go_forward()
                    expect(page.locator("main h1")).to_be_focused()
                    self.assertFalse(words.evaluate("(e, s) => e.value.includes(s)", MARKER))

    def test_c01_back_from_split_does_not_target_restore(self):
        for path in EDITIONS:
            with self.subTest(path=path):
                page = self.open_page(path)
                tab_to(page, "#split")
                page.keyboard.press("Enter")
                expect(page.locator("main h1")).to_be_focused()
                page.go_back()
                expect(page.locator("#restore")).to_be_visible()
                expect(page.locator("#restore")).not_to_be_focused()
