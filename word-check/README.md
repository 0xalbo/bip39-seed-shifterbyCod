# Seed Shifter · English word check

**[Download all three editions for PC](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/refs/heads/dev/word-check/word-check/Seed-Shifter-Word-Check-All.zip)** · [Checksums](SHA256SUMS.txt) · [Test results](#developer-test-results) · [Changes and tests](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/refs/heads/dev/word-check/word-check/Seed-Shifter-Word-Check-Changes.zip)

These unsigned, experimental builds are for **offline practice with disposable public examples only**. Never enter real recovery words, private keys or wallet data. Do not connect a device, sign, broadcast or fund an example.

| Edition | Best for | Browse the files | Download |
| --- | --- | --- | --- |
| **B3 Lite** | Start here for recovery practice. Wallet Lab is excluded. | [B3](B3/) | [Lite.zip](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/refs/heads/dev/word-check/word-check/B3/Lite.zip) |
| B2 Classic | Compare the earlier recovery workflow. | [B2](B2/) | [Classic.zip](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/refs/heads/dev/word-check/word-check/B2/Classic.zip) |
| B4 Pro | Explore the newer recovery tools and dice replay in Expert. | [B4](B4/) | [Pro.zip](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/refs/heads/dev/word-check/word-check/B4/Pro.zip) |

Each edition folder contains the 84 files in its ZIP alongside the ZIP itself. The [original editions](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/0b140ccd0645473d56a5e8ca503342ff9831cfe7) are unchanged. The versions in this folder include the changes described in [the package notes](TESTS.txt).

## Try the word check offline

1. Compare the download's SHA-256 with a trusted copy of [the checksums](SHA256SUMS.txt). On Windows, use PowerShell's `Get-FileHash` with the path to your ZIP. A checksum alone cannot establish who distributed the file.
2. Extract the entire ZIP into a new folder outside cloud sync. Disconnect from networks. Use a clean browser profile without extensions or sync.
3. Open the extracted `index.html`. If you downloaded the combined ZIP, choose an edition. If you downloaded the entire GitHub branch, open `word-check/index.html`.
4. In Workbench or Expert, choose **Restore & verify → English mnemonic**. Clear the example and type `ab` to see local suggestions. Type an invalid word to try **Edit word**. Use **Clear session** when finished.

Suggestions appear only for visible phrase fields. You choose each correction. The app checks the 2,048-word English list, word count and checksum before accepting a phrase. B2 and Wallet Lab require lowercase. The separate BIP39 passphrase may contain free text.

A typo can produce another listed word, and a different phrase can pass its checksum. Compare the full addresses with independently known references at the expected paths. Wallet Lab is outside this exercise.

## Developer test results

The packaged files were tested in offline Chromium on Linux with public examples. These are developer regression checks. No independent audit of these updated builds or native Windows testing has been completed. Earlier audit and test results apply to the earlier files only.

| Scope | Result | Evidence |
| --- | --- | --- |
| Restore & verify, all three editions | 48 of 48 groups passed across six pages | [Word checks](development/results/word-check.json) |
| Other phrase inputs, keyboard and masking | 34 groups passed. Each of the 2,048 words was recognized individually on each of the six pages. | [Form checks](development/results/other-forms.json) |
| Public Bitcoin and Ethereum examples and physical dice | 24 workflows passed | [Workflows](development/results/flows-results.json) |
| Theme and page layouts | 19 pages, 285 layouts and 12 print checks with no recorded errors | [Theme results](development/results/theme-results.json) |
| B4 Expert dice replay | 24 checks passed | [Replay results](development/results/replay.json) |
| B4 Expert address inspector | 79 checks passed using public fixtures | [Inspector results](development/results/keys.json) |

[Additional test logs](development/results/) · [Test scripts](development/checks/) · [Rebuild instructions](development/README.txt) · [Word-check code](development/word-check.js) · [Styles](development/word-check.css)

The [changes ZIP](Seed-Shifter-Word-Check-Changes.zip) contains the development files and results in this folder. The build script requires a separate copy of the earlier Dice Replay collection identified by SHA-256 in the rebuild instructions. It modifies the distributed HTML. The original development project is unavailable.

The [five download checksums](SHA256SUMS.txt) use the filenames shown here. [The test records](development/results/PACKAGES-SHA256.txt) use the longer standalone ZIP names from the build process. The corresponding ZIPs are byte-identical. [The collection manifest](SHA256SUMS) covers the contents of the combined application ZIP.
