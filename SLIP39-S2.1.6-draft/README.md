# Seed Shifter · S2.1.6 draft

**Experimental offline practice only.** This draft is S2.1.5 with two layout corrections. S2.1.5 fixed what five separate AI reviewers found in S2.1.4. No outside person or company has audited it. Never enter real recovery words, shares or private keys. Never fund a wallet made here. S2.1.5 and all older versions are unchanged.

## Downloads

| Package | ZIP | Browse |
| --- | --- | --- |
| B3 Lite | [Lite](downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39-S2.1.6-draft.zip) | [B3 files](Flexible-Dice/B3/) |
| B2 Classic | [Classic](downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39-S2.1.6-draft.zip) | [B2 files](Flexible-Dice/B2/) |
| B4 Pro | [Pro](downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39-S2.1.6-draft.zip) | [B4 files](Flexible-Dice/B4/) |
| All three | [All](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.6-draft-All.zip) | [Unpacked collection](Flexible-Dice/) |
| All three and [Ethereum Broadcaster 0.1.3](../Ethereum-Broadcaster/0.1.3/) | [Collection](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.6-draft-Collection.zip) | [Unpacked collection](Flexible-Dice/) |

Start with B3 Lite. It has no Wallet Lab.

Check the ZIP against the [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract it into a new folder outside cloud sync. Disconnect from the internet and open `index.html`. Look for **S2.1.6 draft** next to the name.

## What is different from S2.1.5

- **Restore & verify** shows the addresses beside the form again. In wide windows the form had moved below them and left a large empty space.
- **Watch only** and **Explore addresses** have room between the note and the address list.

Nothing else changed. For the fixes of the audit see the [S2.1.5 list](../SLIP39-S2.1.5-draft/CHANGES.md).

See [CHANGES.md](CHANGES.md) for details and [TEST-RESULTS.txt](TEST-RESULTS.txt) for what was and was not tested.

## Rebuild it

The original development source is not in this repository. The script edits the released S2.1.1 pages, takes the Broadcaster from `../Ethereum-Broadcaster/0.1.3` and stops if any page is not exactly as expected. It needs Python 3.10 or later and `unzip`. Run it in this folder:

```sh
mkdir source
for z in ../SLIP39-S2.1.1/downloads/*.zip; do unzip -q "$z" -d "source/$(basename "$z" .zip)"; done
python3 build/build.py source output
diff -r output/Seed-Shifter-R3.1-D1-SLIP39-S2.1.6-draft-Collection Flexible-Dice
python3 tests/integrity.py output
```

The pages come out the same with every supported Python version. The ZIP checksums also depend on the compression library (zlib) that Python uses. Python 3.10 to 3.13 with zlib 1.3 and 1.3.2 gave identical ZIPs. With another library, `diff` can report the three edition ZIPs inside the folder and the checksum files that list them. Compare the unpacked pages then.

To run the checks (Node and Playwright with Chromium). Each command fails with an exit code when a check fails:

```sh
export PKG="$PWD/output"
node tests/screens.mjs B3 expert       # place of the result, empty space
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
