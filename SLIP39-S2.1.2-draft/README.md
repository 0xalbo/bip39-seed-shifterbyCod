# Seed Shifter · S2.1.2 draft

**Experimental offline practice only.** This draft fixes 14 findings of the S2.1.1 audit and part of F-15. It has had no outside security audit. Never enter real recovery words, shares or private keys. Never fund a wallet made here. S2.1.1 and all older versions are unchanged.

## Downloads

| Package | ZIP | Browse |
| --- | --- | --- |
| B3 Lite | [Lite](downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39-S2.1.2-draft.zip) | [B3 files](Flexible-Dice/B3/) |
| B2 Classic | [Classic](downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39-S2.1.2-draft.zip) | [B2 files](Flexible-Dice/B2/) |
| B4 Pro | [Pro](downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39-S2.1.2-draft.zip) | [B4 files](Flexible-Dice/B4/) |
| All three | [All](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.2-draft-All.zip) | [Unpacked collection](Flexible-Dice/) |
| All three and the unchanged Ethereum Broadcaster | [Collection](downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1.2-draft-Collection.zip) | [Unpacked collection](Flexible-Dice/) |

Check the ZIP against the [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract it into a new folder outside cloud sync. Disconnect from the internet and open `index.html`. Look for **S2.1.2 draft** next to the name.

## What is different

- The app asks before you leave a page with an unchecked backup or typed rolls.
- Every new backup has three steps: write it down, check your copy, see the addresses. This now covers SLIP39 shares too.
- The home page is grouped by task, and both kinds of backup start from the top.
- Words are numbered. Dice screens show progress. Shares stay visible for three minutes, and you can add more time.
- A rejected dice record is kept. Add one more roll instead of starting over.
- Every edition can restore a BIP39 wallet from its dice record.

See [CHANGES.md](CHANGES.md) for each finding and [TEST-RESULTS.txt](TEST-RESULTS.txt) for what was and was not tested.

## Rebuild it

The original development source is not in this repository. The script edits the released S2.1.1 pages and stops if any page is not exactly as expected. It needs Python 3.10 or later and `unzip`. Run it in this folder:

```sh
mkdir source
for z in ../SLIP39-S2.1.1/downloads/*.zip; do unzip -q "$z" -d "source/$(basename "$z" .zip)"; done
python3 build/build.py source output
diff -r output/Seed-Shifter-R3.1-D1-SLIP39-S2.1.2-draft-Collection Flexible-Dice
python3 tests/integrity.py output
```

`diff` prints nothing when the pages match. The ZIP checksums also match with the same compression library version.

To run the checks for one finding (Node and Playwright with Chromium):

```sh
PKG="$PWD/output" node tests/findings.mjs F01
```
