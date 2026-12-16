"""Address conformance only. Fixed public zero-entropy examples. No signer or external requests."""

import hashlib
import json
import sys
from importlib.metadata import version

from bip_utils import (
    Bip32Secp256k1,
    Bip39MnemonicGenerator,
    Bip39SeedGenerator,
    EthAddrEncoder,
    P2PKHAddrEncoder,
    P2SHAddrEncoder,
    P2TRAddrEncoder,
    P2WPKHAddrEncoder,
)
from playwright.sync_api import sync_playwright
from verify_release import checked_root, chromium


def fixed_case(
    nbytes=16,
    script="84",
    mode="words",
    change=0,
    net="mainnet",
    passphrase="",
    custom="",
):
    data = bytes(nbytes)
    phrase = str(Bip39MnemonicGenerator().FromEntropy(data))
    seed = Bip39SeedGenerator(phrase).Generate(passphrase)
    acct = Bip32Secp256k1.FromSeed(seed)
    tn = net == "testnet"

    def row(i):
        path = {
            "evm": f"m/44'/60'/0'/0/{i}",
            "evm-legacy": f"m/44'/60'/0'/{i}",
            "evm-account": f"m/44'/60'/{i}'/0/0",
        }.get(script, f"m/{script}'/{int(tn)}'/0'/{change}/{i}")
        if custom:
            path = custom[:-1] + str(int(custom[-1]) + i)
        pk = acct.DerivePath(path).PublicKey().RawCompressed().ToBytes()
        if script == "84":
            address = P2WPKHAddrEncoder.EncodeKey(pk, hrp="tb" if tn else "bc")
        elif script == "86":
            address = P2TRAddrEncoder.EncodeKey(pk, hrp="tb" if tn else "bc")
        elif script == "49":
            address = P2SHAddrEncoder.EncodeKey(pk, net_ver=b"\xc4" if tn else b"\x05")
        elif script == "44":
            address = P2PKHAddrEncoder.EncodeKey(pk, net_ver=b"\x6f" if tn else b"\x00")
        else:
            address = EthAddrEncoder.EncodeKey(pk)
        return path, address

    return {
        "E": nbytes * 8,
        "script": script,
        "mode": mode,
        "branch": change,
        "network": net,
        "custom": custom,
        "pass": passphrase,
        "input": {"words": phrase, "hex": data.hex(), "binary": "0" * (8 * nbytes)}[
            mode
        ],
        "rows": [row(i) for i in range(2)],
    }


def cases():
    for width in [16, 20, 24, 28, 32]:
        for mode in ["words", "hex", "binary"]:
            yield fixed_case(width, mode=mode)
    for s in ["44", "49", "84", "86"]:
        for branch in [0, 1]:
            for net in ["mainnet", "testnet"]:
                if (s, branch, net) != ("84", 0, "mainnet"):
                    yield fixed_case(script=s, change=branch, net=net)
    for s in ["evm", "evm-legacy", "evm-account"]:
        yield fixed_case(script=s)
    for pw in ["TREZOR", "caf\u00e9", "cafe\u0301", "caf\u00e9 "]:
        yield fixed_case(passphrase=pw)
    yield fixed_case(custom="m/84'/0'/0'/1/7")


data = list(cases())
assert data[0]["rows"][0][1] == "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu"
assert any(t["rows"][0][1] == "2Mww8dCYPUpKHofjgcXcBCEGmniw9CoaiD2" for t in data)
assert any(
    t["rows"][0][1] == "bc1p5cyxnuxmeuwuvkwfem96lqzszd02n6xdcjrs20cac6yqjjwudpxqkedrcr"
    for t in data
)
assert data[-4]["rows"] == data[-3]["rows"] != data[-2]["rows"]

root = checked_root() / "release"
url = "https://localhost/"
log = dict(
    python=sys.version.split()[0],
    playwright=version("playwright"),
    bip_utils=version("bip-utils"),
    results={},
    errors=[],
    other_requests=[],
)
with sync_playwright() as pw:
    b = pw.chromium.launch(headless=True, executable_path=chromium())
    log["chromium"] = b.version
    for ed in ["workbench", "expert", "watch-only"]:
        artifact = (root / (ed + ".html")).read_bytes()
        p = b.new_page(offline=True, accept_downloads=False, service_workers="block")
        p.set_default_timeout(8000)
        p.on("pageerror", lambda e: log["errors"].append(type(e).__name__))

        def route(r):
            if r.request.url == url:
                r.fulfill(body=artifact, content_type="text/html")
            else:
                log["other_requests"].append(r.request.resource_type)
                r.abort()

        p.route("**/*", route)
        results = []
        log["results"][ed] = dict(
            hash=hashlib.sha256(artifact).hexdigest(), cases=results
        )
        p.goto(url)

        def rows():
            target = p.locator(".address strong")
            target.first.wait_for()
            return target.all_inner_texts()

        if ed == "watch-only":
            p.get_by_role("button", name="Load public BIP84 example").click()
            p.get_by_role("button", name="Explore addresses").click()
            actual = rows()
            results.append(
                dict(
                    case="BIP84 example, first two",
                    match=actual[:2] == [r[1] for r in data[0]["rows"]],
                )
            )
        else:
            p.get_by_text("Restore & verify", exact=True).click()
            for t in data:
                p.select_option("#inputMode", t["mode"])
                p.fill("#words", t["input"])
                p.set_checked("#empty", not t["pass"])
                if t["pass"]:
                    p.fill("#pass", t["pass"])
                p.select_option("#script", t["script"])
                if not t["script"].startswith("evm"):
                    p.select_option("#network", t["network"])
                    p.select_option("#change", str(t["branch"]))
                if t["custom"]:
                    p.get_by_text("Exact custom path", exact=True).click()
                    p.fill("#custom", t["custom"])
                p.click("#derive")
                actual = rows()
                expected = [r[1] for r in t["rows"]]
                paths = all(r[0] in p.locator("main").inner_text() for r in t["rows"])
                results.append(
                    dict(
                        bits=t["E"],
                        script=t["script"],
                        mode=t["mode"],
                        case=len(results) + 1,
                        match=actual == expected and paths,
                    )
                )
        p.close()
    b.close()
assert [len(v["cases"]) for v in log["results"].values()] == [38, 38, 1]
for v in log["results"].values():
    v["passed_case_numbers"] = [i for i, c in enumerate(v["cases"], 1) if c["match"]]
    v["total"] = len(v["cases"])
    del v["cases"]
print(json.dumps(log, indent=2))
assert not log["errors"] and not log["other_requests"]
assert all(v["total"] == len(v["passed_case_numbers"]) for v in log["results"].values())
