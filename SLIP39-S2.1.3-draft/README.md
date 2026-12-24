# Seed Shifter · S2.1.3 draft

**Experimental offline practice only.** This draft fixes the findings of the S2.1.2 audit that concern these pages, except two that are listed as open. It has had no outside security audit of its own. Never enter real recovery words, shares or private keys. Never fund a wallet made here. S2.1.2 and all older versions are unchanged.

## Downloads

| Package | ZIP | Browse |
| --- | --- | --- |
| B3 Lite | [Lite](downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39-S2.1.3-draft.zip) | [B3 files](Flexible-Dice/B3/) |
| B2 Classic | [Classic](downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39-S2.1.3-draft.zip) | [B2 files](Flexible-Dice/B2/) |
| B4 Pro | [Pro](downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39-S2.1.3-draft.zip) | [B4 files](Flexible-Dice/B4/) |
| All three | [All](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.3-draft-All.zip) | [Unpacked collection](Flexible-Dice/) |
| All three and the unchanged Ethereum Broadcaster | [Collection](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.3-draft-Collection.zip) | [Unpacked collection](Flexible-Dice/) |

Start with B3 Lite. It has no Wallet Lab.

Check the ZIP against the [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract it into a new folder outside cloud sync. Disconnect from the internet and open `index.html`. Look for **S2.1.3 draft** next to the name.

## What is different from S2.1.2

- **Restore SLIP39 shares** asks which kind of shares you have when it cannot tell. Before, Split backup shares opened a different wallet without an error.
- The printed recovery card has steps for SLIP39 wallet shares and a worked example. The wallet record has a line for the backup type.
- Changing the randomness source asks before it erases typed dice rolls.
- Restoring from dice says that a roll record has no error check and that you must compare an address.
- Recovery words hide after three minutes, like shares and rolls. You can add more time.
- Wallet Lab in B2 and B4 stays closed until you confirm a warning.
- **Hide now** stays on screen in low windows and at high zoom.

See [CHANGES.md](CHANGES.md) for each finding and [TEST-RESULTS.txt](TEST-RESULTS.txt) for what was and was not tested.

## Rebuild it

The original development source is not in this repository. The script edits the released S2.1.1 pages and stops if any page is not exactly as expected. It needs Python 3.10 or later and `unzip`. Run it in this folder:

```sh
mkdir source
for z in ../SLIP39-S2.1.1/downloads/*.zip; do unzip -q "$z" -d "source/$(basename "$z" .zip)"; done
python3 build/build.py source output
diff -r output/Seed-Shifter-R3.1-D1-SLIP39-S2.1.3-draft-Collection Flexible-Dice
python3 tests/integrity.py output
```

The pages come out the same with every supported Python version. The ZIP checksums also depend on the compression library (zlib) that Python uses. Python 3.10 to 3.13 with zlib 1.3 and 1.3.2 gave identical ZIPs. With another library, `diff` can report the three edition ZIPs inside the folder and the checksum files that list them. Compare the unpacked pages then.

To run the checks (Node and Playwright with Chromium). Each command fails with an exit code when a check fails:

```sh
export PKG="$PWD/output"
node tests/audit.mjs all B3 expert     # findings of the S2.1.2 audit
node tests/findings.mjs F01            # findings of the S2.1.1 audit
node tests/review.mjs all B3 expert
node tests/wallets.mjs wallets.json    # then see tests/wallets.py
```
