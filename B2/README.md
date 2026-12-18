# B2 · Classic

The earlier full edition. Use Classic to compare the original recovery flow and Wallet Lab with Pro.

**Experimental PC build · Offline practice only.** Use public examples. Never enter real wallet data, sign a transaction or connect a device.

## Inspect the application

The 84 files from [`Classic.zip`](Classic.zip) are unpacked here. The ZIP itself, this README and the Git checkout rules are the only extras. The distributed HTML contains bundled JavaScript. The original development project is unavailable.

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

**Codex developer · 66/66 checks passed.** Build labels, recovery guidance, wallet examples, address comparisons, share recovery and navigation. The count includes shared baseline and packaging checks. Classic includes Wallet Lab, transaction previews, signing and hardware wallet controls. It uses the earlier forms and checks consecutive paths together. Leave Wallet Lab closed.

**Independent review of B2 · Pending.** The separate Codex AI auditor reviewed the original 2.5.0 PC package, development snapshots and Build 1. The Fable-labeled report and a second AI report compared Build 1 with the original. Attribution of the second report to Opus is unconfirmed. See [who reviewed what](../README.md#who-audited-what). No approval for real funds or native Windows qualification is on record.

## Verify and download

Compare the ZIP hash with a separately trusted copy. A matching hash alone cannot identify the publisher. This package is unsigned.

```text
f86e4fac626d25f3c102b0d898444e25b92688bc17b352710be0725cf61d4c9b  Classic.zip
```

In Windows PowerShell, run `Get-FileHash .\Classic.zip -Algorithm SHA256` from the download folder. Stop if the hash differs. For a full folder-to-ZIP comparison, see [verify the files](../README.md#verify-the-files).

**[Download Classic.zip · 3.51 MB](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/605d5c622870c9a52132e36ca139182c0b5cd924/B2/Classic.zip)** · [Compare all editions](../README.md)
