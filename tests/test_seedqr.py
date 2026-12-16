"""A03. Import public all-zero BIP39 vectors from in-memory SeedQR images."""

from io import BytesIO

from PIL import Image, ImageOps
from playwright.sync_api import expect
from reportlab.graphics.barcode.qrencoder import (
    QR8bitByte, QRCode, QRErrorCorrectLevel, QRNumber,
)

from offline_browser import CandidateBrowserCase


def qr_png(segment):
    """Render an independent encoder's matrix with a four-module quiet zone."""
    qr = QRCode(None, QRErrorCorrectLevel.L)
    qr.addData(segment)
    qr.make()
    pixels = bytes(0 if dark else 255 for row in qr.modules for dark in row)
    image = Image.frombytes("L", (qr.moduleCount, qr.moduleCount), pixels)
    image = ImageOps.expand(image, border=4, fill=255)
    size = image.width * 8
    buffer = BytesIO()
    image.resize((size, size), Image.Resampling.NEAREST).save(buffer, format="PNG")
    return buffer.getvalue()


class SeedQRTests(CandidateBrowserCase):
    def test_expert(self):
        self.exercise("expert")

    def test_workbench(self):
        self.exercise("workbench")

    def exercise(self, edition):
        # BIP39 English zero-entropy vectors. Standard uses four decimal digits
        # per zero-based word index. Compact carries only the raw entropy.
        for count, last_word, index in ((12, "about", "0003"), (24, "art", "0102")):
            expected = "abandon " * (count - 1) + last_word
            for mode, segment in (
                ("standard", QRNumber("0000" * (count - 1) + index)),
                ("compact", QR8bitByte(bytes(16 if count == 12 else 32))),
            ):
                with self.subTest(words=count, mode=mode):
                    self.check_import(edition, mode, qr_png(segment), expected)

    def check_import(self, edition, mode, png, expected):
        page = self.open_page(f"release/{edition}.html")
        page.locator("#restore").click()
        words = page.locator("#words")
        words.fill("public marker")
        page.get_by_role("button", name="Read QR code", exact=True).click()
        modal = page.locator("#qr-modal")
        modal.locator("select").select_option(mode)
        modal.locator("input[type=file]").set_input_files(
            {"name": "public.png", "mimeType": "image/png", "buffer": png}
        )
        label = ("Replace input with scanned words" if mode == "standard"
                 else "Use bytes as entropy and replace input")
        confirm = modal.get_by_role("button", name=label, exact=True)
        expect(confirm).to_be_visible()
        expect(modal.get_by_text("two trusted full addresses at their recorded paths")).to_be_visible()
        self.assertTrue(words.input_value() == "public marker", "Input replaced before confirmation")
        confirm.click()
        self.assertTrue(words.input_value() == expected, "Imported words differ from public vector")
        page.locator("#empty").check()
        page.locator("#derive").click()
        expect(page.locator(".address strong").first).to_be_visible()
        summary = page.locator("[data-reference-state]")
        expect(summary).to_have_attribute("data-reference-state", "unverified")
        expect(summary).to_contain_text("wallet identity unverified", use_inner_text=True)
