# B3 · Lite

For recovery practice with improved address checks, passphrase masking and printable recovery guides.

**Experimental PC build · Offline practice only.** Use public examples. Never enter real wallet data, sign a transaction or connect a device.

## Inspect the application

The 84 files from [`Lite.zip`](Lite.zip) are unpacked here. The ZIP itself, this README and the Git checkout rules are the only extras. The distributed HTML contains bundled JavaScript. The original development project is unavailable.

| File | What to look for |
| --- | --- |
| [First-run note](EXPERIMENTAL.txt) and [instructions](START-HERE.txt) | Test scope and safety limits |
| [index.html](index.html) | Launcher and links to the three tools |
| [Watch only](release/watch-only.html) | Address exploration using a public example |
| [Workbench](release/workbench.html) and [Expert](release/expert.html) | Recovery interface and embedded application logic |
| [Recovery card](release/recovery-card.html) and [wallet record](release/wallet-record.html) | Printable instructions and settings form |
| [Notices](Notices/) | All 75 third-party notice and supporting files |
| [SHA256SUMS](SHA256SUMS) | SHA-256 for the other 83 files inside the ZIP |

Some HTML files are large. Use **Raw** or download the file and open it in a text editor to inspect the code without running it.

## Test and audit record

**Codex developer · 87/87 checks passed.** Address formatting, nonconsecutive paths, mismatch restrictions, timed passphrase masking, dice warnings, paper forms and the absence of Wallet Lab. The count includes shared baseline and packaging checks. Lite excludes Wallet Lab, signing and hardware connections. Expert still includes key inspection. Leave it unused. A later 92-test run with Lite selected also included five Pro checks.

**Independent review of B3 · Pending.** The separate Codex AI auditor reviewed the original 2.5.0 PC package, development snapshots and Build 1. The Fable-labeled report and a second AI report compared Build 1 with the original. Attribution of the second report to Opus is unconfirmed. See [who reviewed what](../README.md#who-audited-what). No approval for real funds or native Windows qualification is on record.

## Verify and download

Compare the ZIP hash with a separately trusted copy. A matching hash alone cannot identify the publisher. This package is unsigned.

```text
35113f6028767a029ef184728012f8c87cc5e6eb0203b91abf7cfd3d2d443c3f  Lite.zip
```

In Windows PowerShell, run `Get-FileHash .\Lite.zip -Algorithm SHA256` from the download folder. Stop if the hash differs. For a full folder-to-ZIP comparison, see [verify the files](../README.md#verify-the-files).

**[Download Lite.zip · 2.35 MB](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/605d5c622870c9a52132e36ca139182c0b5cd924/B3/Lite.zip)** · [Compare all editions](../README.md)
