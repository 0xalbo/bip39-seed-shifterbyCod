# Seed Shifter · S2.1.5 draft

**Experimental offline practice only.** This draft fixes what five separate AI reviewers found in S2.1.4. No outside person or company has audited it. Never enter real recovery words, shares or private keys. Never fund a wallet made here. S2.1.4 and all older versions are unchanged.

## Downloads

| Package | ZIP | Browse |
| --- | --- | --- |
| B3 Lite | [Lite](downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39-S2.1.5-draft.zip) | [B3 files](Flexible-Dice/B3/) |
| B2 Classic | [Classic](downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39-S2.1.5-draft.zip) | [B2 files](Flexible-Dice/B2/) |
| B4 Pro | [Pro](downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39-S2.1.5-draft.zip) | [B4 files](Flexible-Dice/B4/) |
| All three | [All](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.5-draft-All.zip) | [Unpacked collection](Flexible-Dice/) |
| All three and [Ethereum Broadcaster 0.1.3](../Ethereum-Broadcaster/0.1.3/) | [Collection](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.5-draft-Collection.zip) | [Unpacked collection](Flexible-Dice/) |

Start with B3 Lite. It has no Wallet Lab.

Check the ZIP against the [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract it into a new folder outside cloud sync. Disconnect from the internet and open `index.html`. Look for **S2.1.5 draft** next to the name.

## What is different from S2.1.4

- **Passphrase and settings.** The backup steps and result pages now tell you to write down the passphrase, address type and paths. Without them the words alone may not be enough.
- **Typed dice rolls** are no longer erased or replaced without a question.
- **QR codes with secrets** and the words of Split backup shares close after three minutes. You can keep them open longer.
- **Replaying SLIP39 dice** can compare the first address with your record, and says when the wallet is not confirmed.
- A mistyped address, a wrong paste into **Watch only** and a key file without an address get a clear message.
- **Send Offline** refuses token contracts as receivers (B2 and B4).
- The settings record has more room for addresses.
- QR pictures can be read in WebKit, the engine of Safari. This was tested on Linux only.
- The Collection contains Ethereum Broadcaster 0.1.3.

See [CHANGES.md](CHANGES.md) for each finding and [TEST-RESULTS.txt](TEST-RESULTS.txt) for what was and was not tested.

## Rebuild it

The original development source is not in this repository. The script edits the released S2.1.1 pages, takes the Broadcaster from `../Ethereum-Broadcaster/0.1.3` and stops if any page is not exactly as expected. It needs Python 3.10 or later and `unzip`. Run it in this folder:

```sh
mkdir source
for z in ../SLIP39-S2.1.1/downloads/*.zip; do unzip -q "$z" -d "source/$(basename "$z" .zip)"; done
python3 build/build.py source output
diff -r output/Seed-Shifter-R3.1-D1-SLIP39-S2.1.5-draft-Collection Flexible-Dice
python3 tests/integrity.py output
```

The pages come out the same with every supported Python version. The ZIP checksums also depend on the compression library (zlib) that Python uses. Python 3.10 to 3.13 with zlib 1.3 and 1.3.2 gave identical ZIPs. With another library, `diff` can report the three edition ZIPs inside the folder and the checksum files that list them. Compare the unpacked pages then.

To run the checks (Node and Playwright with Chromium). Each command fails with an exit code when a check fails:

```sh
export PKG="$PWD/output"
node tests/fresh.mjs all B3 expert     # findings of the S2.1.4 audit
node tests/open.mjs all B3 expert      # points that S2.1.3 left open
node tests/open.mjs pages
node tests/audit.mjs all B3 expert     # findings of the S2.1.2 audit
node tests/findings.mjs F01            # findings of the S2.1.1 audit
node tests/review.mjs all B3 expert
node tests/wallets.mjs wallets.json    # then see tests/wallets.py
node tests/clipboard.mjs B3 expert
python3 tests/webkit.py B3 expert      # needs WebKitGTK, WebKitWebDriver and xvfb-run
```
