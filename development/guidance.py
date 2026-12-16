"""Review-only wording for A01, A02, A05, A06 and A07. No state changes."""

from .patch import replace_once


PASSPHRASE = (
    "BIP39 uses Unicode NFKD normalization. Equivalent spellings can open the "
    "same wallet. Preserve case and spaces, including trailing spaces."
)
DEVICES = (
    "Ledger, Trezor and Keystone tests used simulations only. "
    "Physical device compatibility is unverified."
)


def apply(name: str, html: str) -> str:
    if name == "index.html":
        html = replace_once(
            html,
            "Never enter a live wallet’s recovery words or private keys.",
            "Never enter a live wallet’s recovery words or private keys. "
            "This build is unsigned. A bundled checksum cannot identify the publisher. "
            "Verify the download against a separately trusted record.",
        )
        return replace_once(
            html,
            "Use Wallet Lab to sign ETH and ERC-20 transfers with Ledger, Trezor or Keystone.",
            "Wallet Lab supports ETH and ERC-20 transfers. " + DEVICES,
        )
    if name == "START-HERE.txt":
        html = replace_once(
            html,
            """If you downloaded Seed-Shifter-2.5.0.html by itself, open it directly.
It is the same file as release/expert.html and works on its own. You
can also open any edition directly from the extracted release folder.""",
            """This experimental build is for review only. The separately distributed
standalone HTML file was unavailable for comparison with Expert.""",
        )
        return replace_once(
            html,
            """  Leave        After 10 idle minutes the offline screen requires Resume.
               At 15 minutes unsaved work clears. Hide now, Escape outside
               a dialog or leaving Wallet Lab clears that lab immediately.
               Choose Clear session before stepping away.""",
            """  Hide         Hide now or Escape outside a dialog masks the screen.
               Anyone can resume without a password. Ordinary inputs can
               reappear. Manually hiding or leaving Wallet Lab clears its
               draft immediately. Reject pending prompts on the device.

  Idle         The screen hides after 10 idle minutes. Unsaved work clears
               after 15 idle minutes. Resume restarts the timer.

  Leave        Choose Clear session before stepping away. This resets the
               app but cannot guarantee that all copies are erased.""",
        )

    labels = {
        "release/expert.html": r"Expert \xB7 Test data only",
        "release/workbench.html": r"Workbench \xB7 Test data only",
        "release/watch-only.html": "Watch only",
    }
    if name not in labels:
        return html
    watch = name == "release/watch-only.html"
    label = "Experimental  /  " + labels[name]
    html = replace_once(
        html, label,
        label + ". Unsigned. Verify the publisher separately. Anyone can resume."
        + ("" if watch else " Hide now exits Wallet Lab."),
    )
    html = replace_once(
        html, ". Resume to restart the timer.",
        ". Anyone can resume without a password and restart the timer. "
        "Choose Clear session before leaving.",
    )
    if watch:
        return html

    # Keep the initial advice, ordinary edit state and special-character
    # warning aligned. Leave the detection logic and derivation untouched.
    old = "Every passphrase selects a different wallet. Spaces and case matter."
    warning = "Spacing, normalization or invisible characters detected. Check your exact record."
    html = replace_once(html, f'("{old}")', f'("{PASSPHRASE}")')
    html = replace_once(html, f'"{warning}":"{old}"', f'"{warning} {PASSPHRASE}":"{PASSPHRASE}"')
    html = replace_once(
        html, "Hide now, Escape and leaving the lab clear your work.",
        "Hide now, Escape outside a dialog or leaving Wallet Lab clears the lab draft.",
    )
    if name == "release/expert.html":
        html = replace_once(
            html, "Sign Ethereum mainnet ETH or tokens with hardware, QR or a test account.",
            "Ethereum mainnet ETH and tokens. Hardware tests used simulations only.",
        )
        html = replace_once(
            html, "Device tests used simulations only.", DEVICES,
        )
        html = replace_once(html, "Device tests used simulations.", DEVICES)
    # This heading precedes the Sepolia device choices in both editions.
    heading = r"Sepolia \xB7 Use a disposable test wallet"
    return replace_once(html, heading, heading + ". Hardware tests used simulations only.")
