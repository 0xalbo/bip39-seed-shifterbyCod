# B3 · Lite

For recovery practice with improved address checks, passphrase masking and printable recovery guides.

**Experimental PC build · Offline practice only.** Use public examples. Never enter real wallet data, sign a transaction or connect a device.

**Word list update.** On the opening screen, choose **BIP39 English word list** to browse or look up all 2,048 words without entering a phrase. The default is **1–2048**, followed by **0–2047**. In Legacy tools, **Words only** is also available. [See the numbering examples](../README.md#english-word-list).

## Inspect the application

The 84 files from [`Lite.zip`](Lite.zip) are unpacked here. The ZIP itself, this README and the Git checkout rules are the only extras. The distributed HTML contains bundled JavaScript. The original development project is unavailable.

| File | What to look for |
| --- | --- |
| [First-run note](EXPERIMENTAL.txt) and [instructions](START-HERE.txt) | Test scope and safety limits |
| [index.html](index.html) | Launcher, English word list and links to the three tools |
| [Watch only](release/watch-only.html) | Address exploration using a public example |
| [Workbench](release/workbench.html) and [Expert](release/expert.html) | Recovery interface and embedded application logic |
| [Recovery card](release/recovery-card.html) and [wallet record](release/wallet-record.html) | Printable instructions and settings form |
| [Notices](Notices/) | All 75 third-party notice and supporting files |
| [SHA256SUMS](SHA256SUMS) | SHA-256 for the other 83 files inside the ZIP |

Some HTML files are large. Use **Raw** or download the file and open it in a text editor to inspect the code without running it.

## Test and audit record

**Word list update · 19/19 developer tests passed.** The developer checked both numbering systems, the complete list, invalid numbers, reset behavior, signed shifts, QR decoding from images and public address examples on this ZIP. [Test scope](../README.md#testing-results)

**Earlier ZIP · Codex developer · 87/87 checks passed.** Address formatting, nonconsecutive paths, mismatch restrictions, timed passphrase masking, dice warnings, paper forms and the absence of Wallet Lab. The count includes shared baseline and packaging checks. Lite excludes Wallet Lab, signing and hardware connections. Expert still includes key inspection. Leave it unused. A later 92-test run with Lite selected also included five Pro checks.

**Independent review of B3 · Pending.** The separate Codex AI auditor reviewed the original 2.5.0 PC package, development snapshots and Build 1. The Fable-labeled report and a second AI report compared Build 1 with the original. Neither covered this download. Attribution of the second report to Opus is unconfirmed. See [who reviewed what](../README.md#who-audited-what). No approval for real funds or native Windows qualification is on record.

## Verify and download

Compare the ZIP hash with a separately trusted copy. A matching hash alone cannot identify the publisher. This package is unsigned.

```text
cb2576bda862c8c59125207660939f42d66401955bbe388da55a3db0fdaafbe8  Lite.zip
```

In Windows PowerShell, run `Get-FileHash .\Lite.zip -Algorithm SHA256` from the download folder. Stop if the hash differs. For a full folder-to-ZIP comparison, see [verify the files](../README.md#verify-the-files).

**[Download Lite.zip · 2.36 MB](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/008531fbd20e5181ddccdbb9f680693e7464503f/B3/Lite.zip)** · [Compare all editions](../README.md)
