"""Exercise local release pages without a server, user profile or network."""

import os
import shutil
import unittest
from functools import cache
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

from verify_baseline import ROOT, verify_baseline


ORIGIN = "https://seed-shifter.invalid/"


@cache
def packaged_files():
    """Use only bytes extracted from the verified, checked-in PC ZIP."""
    from development.package import verify

    # verify() compares the entire ZIP with the pinned build before extraction.
    # A missing or changed artifact fails the run. There is no fixture fallback.
    data = verify()
    with TemporaryDirectory() as folder, ZipFile(BytesIO(data)) as archive:
        archive.extractall(folder)
        root = Path(folder)
        return {p.relative_to(root).as_posix(): p.read_bytes()
                for p in root.rglob("*") if p.is_file()}


class OfflineBrowserCase(unittest.TestCase):
    @classmethod
    def load_pages(cls):
        verify_baseline()
        return {
            path.relative_to(ROOT).as_posix(): path.read_bytes()
            for path in [ROOT / "index.html", *(ROOT / "release").glob("*.html")]
        }

    @classmethod
    def setUpClass(cls):
        cls.pages = cls.load_pages()
        engine = sync_playwright().start()
        cls.addClassCleanup(engine.stop)
        binary = os.environ.get("TEST_CHROMIUM") or shutil.which("chromium")
        cls.browser = engine.chromium.launch(executable_path=binary, headless=True)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context(
            offline=True, service_workers="block", accept_downloads=False
        )
        self.unexpected = []
        self.addCleanup(self.assertEqual, self.unexpected, [])
        self.addCleanup(self.context.close)
        self.context.set_default_timeout(5000)
        self.context.route("**/*", self._route)
        self.context.on("weberror", lambda _: self.unexpected.append("page error"))
        self.page = self.context.new_page()
        self.page.on("websocket", lambda _: self.unexpected.append("WebSocket"))
        self.page.on("popup", lambda _: self.unexpected.append("popup"))

    def _route(self, route):
        request = route.request
        if request.method == "GET" and request.resource_type == "document":
            for path, body in self.pages.items():
                if request.url == ORIGIN + path:
                    route.fulfill(body=body, content_type="text/html; charset=utf-8")
                    return
        # Do not log URLs, request contents, console messages or page errors.
        self.unexpected.append(request.resource_type)
        route.abort()

    def open_page(self, path):
        self.assertIn(path, self.pages)
        self.page.goto(ORIGIN + path)
        return self.page


class CandidateBrowserCase(OfflineBrowserCase):
    """Run candidate workflows on the extracted application, never the import."""

    @classmethod
    def load_pages(cls):
        return {name: body for name, body in packaged_files().items() if name.endswith(".html")}
