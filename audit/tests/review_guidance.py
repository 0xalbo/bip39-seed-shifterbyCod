"""Offline UI acceptance checks. Run with python -B review_guidance.py /path/to/dev_clone [--first]."""

from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
import json
import re

from bip_utils import (
    Bip39MnemonicGenerator,
    Bip39SeedGenerator,
    Bip32Secp256k1,
    P2WPKHAddrEncoder,
)
from playwright.sync_api import sync_playwright, expect
from pypdf import PdfReader

from review_fixture import candidate
from verify_release import chromium, checked_root, ROOT

docs = candidate()
assert checked_root() == ROOT
originals = {
    "original/" + ed + ".html": (ROOT / "release" / (ed + ".html")).read_bytes()
    for ed in ("workbench", "expert")
}

digest = sha256(
    "".join(
        f"{sha256(body).hexdigest()}  {name}\n" for name, body in sorted(docs.items())
    ).encode()
).hexdigest()
report = {
    "manifest_sha256": digest,
    "playwright": version("playwright"),
    "pypdf": version("pypdf"),
    "pdf_pages": {},
    "unsigned": [],
    "device_disclosures": [],
    "lab_forms": [],
    "restore": {},
    "original_raw_labels": {},
}
origin = "https://guidance.invalid/"
rejected = []


def route(r):
    u = r.request.url
    key = u.removeprefix(origin)
    if (
        u.startswith(origin)
        and (key in docs or key in originals)
        and key.endswith(".html")
        and r.request.method == "GET"
        and r.request.resource_type == "document"
    ):
        return r.fulfill(
            body=originals[key] if key in originals else docs[key],
            content_type="text/html; charset=utf-8",
        )
    rejected.append("unexpected request")
    r.abort()


# Public zero-entropy vector. Compare the two outputs and expected equivalences.
phrase = str(Bip39MnemonicGenerator().FromEntropy(bytes(16)))


def reference(passphrase):
    seed = Bip39SeedGenerator(phrase).Generate(passphrase)
    account = Bip32Secp256k1.FromSeed(seed)
    addrs = []
    for index in (0, 1):
        path = f"m/84'/0'/0'/0/{index}"
        key = account.DerivePath(path).PublicKey().RawCompressed().ToBytes()
        addrs.append(P2WPKHAddrEncoder.EncodeKey(key, hrp="bc"))
    return sha256("\n".join(addrs).encode()).hexdigest()


zero, accent, spaced, ascii_case = map(reference, ["", "café", "café ", "TREZOR"])
assert len({zero, accent, spaced, ascii_case}) == 4
cases = [
    ("caf\xe9", accent),
    ("cafe\u0301", accent),
    ("caf\xe9 ", spaced),
    ("TREZOR", ascii_case),
    ("ＴＲＥＺＯＲ", ascii_case),
]
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, executable_path=chromium())
    report["chromium"] = browser.version
    context = browser.new_context(
        offline=True, service_workers="block", accept_downloads=False
    )
    context.route("**/*", route)
    context.on("weberror", lambda _: rejected.append("page error"))
    p = context.new_page()
    p.set_default_timeout(5000)
    for name, body in originals.items():
        p.goto(origin + name)
        p.click("#restore")
        modes = []
        for mode in ("hex", "binary"):
            p.select_option("#inputMode", mode)
            field = p.locator("#words")
            expect(field).to_have_accessible_name(
                re.compile("single spaces between words")
            )
            assert "single spaces between words" in field.locator("..").inner_text()
            modes.append(mode)
        report["original_raw_labels"][name] = {
            "sha256": sha256(body).hexdigest(),
            "modes_with_word_spacing_advice": modes,
        }
    p.goto(origin + "index.html")
    warning = p.locator(".warning")
    assert warning.is_visible() and "unsigned" in warning.inner_text()
    assert "checksum cannot identify the publisher" in warning.inner_text()
    assert warning.bounding_box()["y"] < p.locator(".expert").bounding_box()["y"]
    report["unsigned"].append("index")
    expert = p.locator(".expert #signing")
    assert expert.is_visible() and all(
        k in expert.inner_text()
        for k in (
            "Ledger",
            "Trezor",
            "Keystone",
            "simulations only",
            "compatibility is unverified",
        )
    )
    report["device_disclosures"].append("index/Expert")
    p.goto(origin + "release/wallet-record.html")
    assert p.locator("dd").count() == 17 and not any(p.locator("dd").all_inner_texts())
    for size in ("A4", "Letter"):
        pdf = PdfReader(BytesIO(p.pdf(format=size)))
        assert len(pdf.pages) == 1
        text = " ".join(pdf.pages[0].extract_text().split())
        for notice in (
            "Do not record any mnemonic",
            "Labels cannot authenticate shares.",
            "Never write share words here.",
            "Set label",
            "Threshold (required)",
            "Original set size (total)",
            "Member 1 label",
            "Member 2 label",
            "Member 3 label",
            "Pairs rehearsed (labels only)",
            "test every pair separately",
            "Never destroy an existing backup based on a rehearsal.",
        ):
            assert notice in text, notice
        report["pdf_pages"][size] = len(pdf.pages)
    for ed in ("watch-only", "expert", "workbench"):
        url = origin + "release/" + ed + ".html"
        p.goto(url)
        notice = p.locator(".strip .risk")
        assert (
            notice.is_visible()
            and "Unsigned. Verify the publisher separately." in notice.inner_text()
        )
        report["unsigned"].append(ed)
        if ed == "watch-only":
            continue
        if ed == "expert":
            assert "simulations only" in p.locator("#walletLab").inner_text()
            report["device_disclosures"].append("expert/home")
        menus = [("", "method", ["method-words"]), ("#mewMode", "send", ["mew-words"])]
        if ed == "expert":
            menus[1][2].append("mainnet-words")
            menus.append(("#openAssets", "asset", ["asset-words"]))
        for menu, group, paths in menus:
            for path in paths:
                p.goto(url)
                p.click("#walletLab")
                if menu:
                    p.click(menu)
                if group != "send" or ed == "expert":
                    main = p.locator("main").inner_text()
                    for device in ("ledger", "trezor", "qr"):
                        choice = p.locator("#" + group + "-" + device)
                        assert choice.is_visible()
                        assert main.index("simulations only") < main.index(
                            choice.inner_text()
                        )
                    if group != "method":
                        assert "compatibility is unverified" in main
                    key = ed + "/" + group
                    if key not in report["device_disclosures"]:
                        report["device_disclosures"].append(key)
                p.click("#" + path)
                for value in (None, "public", "e\u0301", "\u00e9", "public ", ""):
                    if value is not None:
                        p.fill("#passphrase", value)
                    current = p.locator("main").inner_text()
                    assert "Every passphrase selects a different wallet" not in current
                    assert "Unicode NFKD normalization" in current
                    assert "Equivalent spellings can open the same wallet" in current
                    assert "including trailing spaces" in current
                    if value in ("\u00e9", "public "):
                        assert (
                            "Spacing, normalization or invisible characters" in current
                        )
                report["lab_forms"].append(ed + "/" + path)
        p.goto(url)
        p.click("#restore")
        p.check("#empty")
        field = p.locator("#words")
        rows = p.locator(".address strong")

        def verify(expected):
            assert rows.count() == 0
            p.click("#derive")
            expect(rows).to_have_count(2)
            assert (
                sha256("\n".join(rows.all_inner_texts()).encode()).hexdigest()
                == expected
            )

        for mode, label, value in (
            ("hex", "hexadecimal digits without spaces or separators", "00" * 16),
            (
                "binary",
                "binary digits (0 or 1) without spaces or separators",
                "0" * 128,
            ),
            (
                "words",
                "single spaces between words",
                phrase,
            ),
        ):
            p.select_option("#inputMode", mode)
            assert field.input_value() == ""
            expect(field).to_have_accessible_name(re.compile(re.escape(label)))
            assert label in field.locator("..").inner_text()
            assert p.get_by_role("button", name="Read QR code").is_visible() == (
                mode == "words"
            )
            field.fill(value)
            verify(zero)
        p.uncheck("#empty")
        for value, expected in cases:
            p.fill("#pass", value)
            verify(expected)
        report["restore"][ed] = {"format_changes": 3, "passphrase_cases": len(cases)}
    context.close()
    browser.close()
assert not rejected
report["unexpected_events"] = len(rejected)
print(json.dumps(report, indent=2))
