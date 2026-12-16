"""C03/C04. Label the disposable exercise without changing wallet operations."""

from hashlib import sha256
import sys

from .fixture import fixture, manifest
from .patch import refresh_policy, replace_once


NAME = "Experimental Build 2"
SCOPE = "Do not sign or connect devices."
EXAMPLE = "Load public BIP84 example"
LAB = "Wallet Lab is outside this exercise. " + SCOPE
BUILD1_DIGEST = "45d4b5ea513a756e01ed649c9ad575afe2f0c6e188342a29f19cc676f2f803a9"

INTRO = f"""Seed Shifter 2.5.0 PC  |  {NAME}
Offline testing with disposable examples only

{SCOPE} Never use a real backup or private key.
Do not fund any example or broadcast anything. This build is unsigned.

1. Extract the whole ZIP into a new local folder outside cloud sync.
2. Disconnect from networks. Open index.html in a clean browser profile
   with sync and extensions disabled. Check for {NAME}.
3. Choose Watch only, then {EXAMPLE}. Set Address count
   to 2 and choose Explore addresses. Expect two receive addresses.
   Choose Clear session afterward.

No installation, server or account is required. Keep index.html beside
the release folder. The app still contains signing and device controls.
Leave Wallet Lab closed.
"""

FIRST_RUN = INTRO + "See START-HERE.txt for the offline test scope.\n"

GUIDE = INTRO + """
OFFLINE RECOVERY PRACTICE

Watch only    Start here. Use only the built-in public example. Keep
              personal addresses, account keys and descriptors out.

Workbench     To check a public BIP39 example, select Restore & verify.
              Compare two full addresses with independent records for
              the same network, account, branch and paths.

Expert        For the same check, select Restore & verify. Leave private
              key, transfer and device controls alone.

The second reference checks the next consecutive path. For a separate,
nonconsecutive record, check its exact path on its own. A partial match
does not check another path. On any mismatch, stop. Check the backup,
passphrase and settings. A failed pair requires a fresh trusted pair.

Use browser Back from an edition home screen to return to the launcher.
The two printable forms are blank examples. Do not record live data.
The exercise excludes signing on every network, including Sepolia,
device connections, account unlocks, transfers and broadcasts.
These instructions describe the test scope. The controls remain present.

BEFORE LEAVING

Hide now masks the screen. Anyone can resume without a password. Ordinary
inputs can reappear after a tab change. Manually hiding or leaving Wallet
Lab clears its draft. At 10 idle minutes the screen hides. At 15 idle
minutes unsaved work clears. Resume restarts the timer. Choose Clear
session before stepping away. It cannot guarantee memory erasure.

Check the ZIP digest against a separately trusted record before use.
The build label and included checksums cannot identify the publisher.
Native Windows startup and physical devices remain unverified.
"""


def launcher(page: str) -> str:
    for old, new in (
        ("<title>Seed Shifter · Offline editions</title>",
         f"<title>Seed Shifter · {NAME} · Offline editions</title>"),
        ('class="flag">Experimental</span>', f'class="flag">{NAME}</span>'),
        ("<strong>Use disposable samples only.</strong>",
         f"<strong>Offline samples only. {SCOPE}</strong> Start with Watch only and choose {EXAMPLE}."),
        ("<strong>Ethereum mainnet signing</strong>Wallet Lab supports ETH and ERC-20 transfers.",
         "<strong>Recovery checks</strong>Use public test vectors only. Leave Wallet Lab closed."),
        ("Includes all Workbench tools.", "Signing controls remain available but are outside this exercise."),
        ("Create a BIP39 seed, rehearse recovery or split a backup. Sign on Sepolia only. "
         "Ethereum mainnet is preview only.",
         "Rehearse BIP39 recovery with disposable examples. Leave Wallet Lab closed, including Sepolia."),
        ("Explore addresses from an account public key or Bitcoin descriptor. No seed words, private keys or signing.",
         f"Start here with {EXAMPLE}. Explore two public addresses without a seed or a device."),
    ):
        page = replace_once(page, old, new)
    return page


def edition(page: str, label: str) -> str:
    page = replace_once(page, " · Experimental</title>", f" · {NAME}</title>")
    page = replace_once(page, '"v2.5.0"', '"v2.5.0 · B2"')
    watch = label == "Watch only"
    original = label if watch else label + r" \xB7 Test data only"
    start = f"Choose {EXAMPLE}." if watch else "Start with the Watch only example."
    page = replace_once(
        page, "Experimental  /  " + original + ". Unsigned. Verify the publisher separately.",
        f"{NAME} / {label}. Unsigned. Disposable tests only. {SCOPE} {start}",
    )
    if watch:
        return page

    # Change visible copy only. Keep warnings, control names and event handlers.
    corrections = [
        ("Sign a Sepolia test transfer or preview Ethereum mainnet offline.",
         "Outside this exercise, including Sepolia. " + SCOPE),
        ("Use a disposable test wallet. Hardware tests used simulations only.",
         "Outside this exercise. Hardware tests used simulations only."),
        ("Never connect a funded device.", SCOPE),
        ("Practice without a wallet", "Sepolia example outside this exercise"),
        ("We fill in a public test account, recipient and fees. Review and sign the example offline. Nothing is sent.",
         "Return to the launcher and choose Watch only for the public BIP84 example."),
        ("Prepare and sign a transaction here. This offline tool never sends it to the network.", LAB),
        ("Use a prefilled example or unlock a disposable test account.", "Do not unlock accounts or sign."),
        ("Choose an asset before opening an account. Start over to change it.", LAB),
        ("Use an unfunded disposable account only.", SCOPE),
        ("Connect a test device", "Device connection outside this exercise"),
    ]
    if label == "Expert":
        corrections.extend([
            ("Ethereum mainnet ETH and tokens. Hardware tests used simulations only.",
             "Outside this exercise. Hardware tests used simulations only."),
            ("Sign on Ethereum mainnet or rehearse on Sepolia. This offline file never checks balances or broadcasts.", LAB),
            ("Choose ETH, USDC, USDT or DAI. Use a hardware wallet, encrypted keystore or disposable key.",
             "Token transfers are outside this exercise. Do not unlock accounts."),
            ("Choose a signer, import a MEW helper for legacy fees or preview a transfer without unlocking.",
             "Leave transfer and account controls alone."),
            ("Use unfunded test accounts only.", SCOPE),
            ("Sign with a hardware wallet", "Hardware signing outside this exercise"),
            ("Unlock on the device and verify the transfer on its screen. Your private key stays on the device.", SCOPE),
            ("Unlock a software account", "Software accounts outside this exercise"),
        ])
    else:
        corrections.extend([
            ("Sign Ethereum mainnet ETH or tokens with hardware, QR or a test account.", LAB),
            ("Review a Sepolia transfer or preview Ethereum mainnet without a key. No balance lookup or broadcast.", LAB),
            ("Sign test ETH on Sepolia or preview a mainnet transfer without unlocking.",
             "Leave transfer and account controls alone."),
        ])
    for old, new in corrections:
        page = replace_once(page, old, new)
    return page


def application() -> dict[str, bytes]:
    files = fixture()
    if sha256(manifest(files)).hexdigest() != BUILD1_DIGEST:
        raise ValueError("Unexpected Build 1 inputs")
    files["START-HERE.txt"] = GUIDE.encode("ascii")
    files["index.html"] = launcher(files["index.html"].decode()).encode()
    for label in ("Expert", "Workbench", "Watch only"):
        name = "release/" + label.lower().replace(" ", "-") + ".html"
        before = files[name].decode()
        files[name] = refresh_policy(before, edition(before, label)).encode()
    return files


if __name__ == "__main__":
    sys.stdout.buffer.write(manifest(application()))
