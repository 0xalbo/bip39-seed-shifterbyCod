# Seed Shifter · PC

Practise BIP39 recovery and compare addresses using disposable public examples. **Start with B3 Lite R3.1 D1** for offline practice. It excludes Wallet Lab, signing and hardware connections.

## Latest downloads · R3.1 Design 1 (D1)

Use **All editions** to return from a tool to the chooser. Both collections have this shortcut. The individual ZIPs open just one edition.

- **[Full collection with the separate Broadcaster app](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/219a4dd964defd8781a82ae5beffc5d0335878dc/R3.1-D1/downloads/Seed-Shifter-R3.1-D1-Collection.zip)**. Choose **Broadcaster** to open its local HTML file in a new tab. Only use **Try example**. No wallet data is passed to the app.
- **[B2, B3 and B4 only](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/219a4dd964defd8781a82ae5beffc5d0335878dc/R3.1-D1/downloads/Seed-Shifter-R3.1-Design-1-All.zip)**. Choose **Broadcaster ZIP** to download the separate app from GitHub on a connected download computer. Keep the practice PC offline.

The standalone ZIPs are unchanged. Collection pages add navigation and have their own checksums. Extract the entire collection into a new folder and keep its structure intact.

### Standalone editions

| Edition | What’s inside | Download |
| --- | --- | --- |
| [B3 Lite](R3.1-D1/Flexible-Dice/B3/) | Recovery practice, address comparisons and printable guides | **[B3 Lite R3.1 D1 ZIP](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/28e087c029b7abfad1098dd1f5be8ecaf200eb9d/R3.1-D1/downloads/Seed-Shifter-B3-Lite-R3.1-Design-1.zip)** |
| [B2 Classic](R3.1-D1/Flexible-Dice/B2/) | Classic recovery tools and Wallet Lab | [B2 Classic R3.1 D1 ZIP](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/28e087c029b7abfad1098dd1f5be8ecaf200eb9d/R3.1-D1/downloads/Seed-Shifter-B2-Classic-R3.1-Design-1.zip) |
| [B4 Pro](R3.1-D1/Flexible-Dice/B4/) | Flexible dice in Expert, recovery tools and Wallet Lab | [B4 Pro R3.1 D1 ZIP](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/28e087c029b7abfad1098dd1f5be8ecaf200eb9d/R3.1-D1/downloads/Seed-Shifter-B4-Pro-R3.1-Design-1.zip) |

**Experimental and unsigned.** Use the ZIPs above on a disconnected PC. Never enter real wallet data, private keys or recovery phrases. Leave Wallet Lab and private key inspection closed. Do not sign, connect hardware wallets, fund examples or broadcast. Word shifting is reversible and provides no encryption.

1. Compare the ZIP with [D1 SHA-256 checksums](R3.1-D1/downloads/SHA256SUMS.txt). Extract the entire ZIP into a fresh local folder outside cloud sync.
2. Disconnect from the internet. Open `index.html` in a clean browser profile without extensions or sync. Look for **R3.1 D1** on the opening screen.
3. Choose **Watch only** and load the public BIP84 example. Clear the session when finished.

If you downloaded the whole repository, open [R3.1-D1/Flexible-Dice/index.html](R3.1-D1/Flexible-Dice/index.html) after extraction.

**Original R3.1** · [Download the original ZIPs](R3.1/downloads/) or [browse the original files](R3.1/Flexible-Dice/). The top-level `index.html`, `B2`, `B3` and `B4` retain the [earlier PC editions](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/0b140ccd0645473d56a5e8ca503342ff9831cfe7).

### Ethereum Broadcaster 0.1.1 · separate download

[Download the Broadcaster ZIP](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/eb1fe9a80b21386b809e71520119cc18483f615e/Ethereum-Broadcaster/downloads/Seed-Shifter-Broadcast-0.1.1.zip) · [Browse files and limits](Ethereum-Broadcaster/0.1.1/)

**Simulation only.** On a separate computer open `Seed-Shifter-Broadcast.html` and choose **Try example**. Keep the offline editions disconnected. The broadcaster contains a live submission path that can spend funds. Never load a real transaction or wallet secret.

## What changed

**Design 1** gives each edition a shorter path to common tasks. Create shows word count and randomness options before wallet settings. The wallet calculations and recovery methods are unchanged.

### R3.1 and Broadcaster 0.1.1

- **Hybrid dice.** Review, copy and result screens explain that device randomness also contributes. Rolls alone cannot restore this wallet. Keep the generated words and any passphrase separately.
- **Restore.** After switching tabs, focus can return to the Show button while the input stays concealed. A newer focus choice takes priority.
- **Broadcaster.** A delayed clipboard response can no longer report success or failure for an older result or copy request.

The broadcaster still rejects a synthetic 32-byte legacy transaction because that length can also represent a hash or private key. The protective filter and wallet calculations are unchanged.

## Verify the files

Use Windows PowerShell in your download folder with the filename you downloaded. Compare the result with the matching entry in [SHA-256 checksums for all downloads](SHA256SUMS.txt).

```powershell
Get-FileHash .\Seed-Shifter-B3-Lite-R3.1-Design-1.zip -Algorithm SHA256
```

Stop if the value differs from a separately trusted digest. A bundled checksum cannot authenticate the publisher.

## English word list

Open **BIP39 English word list** on any extracted edition’s opening screen. You can also choose **Word list** on the comparison page. No recovery phrase is needed.

| Numbering | First word | Second word | Last word |
| --- | --- | --- | --- |
| **1–2048** (default) | 1 · abandon | 2 · ability | 2048 · zoo |
| **0–2047** (BIP39 indices) | 0 · abandon | 1 · ability | 2047 · zoo |

Check which numbering your public example uses before entering numbers in **Legacy tools**. A number such as 1 represents a different word in each row. The third option, **Words only**, hides list numbers. Changing the display leaves SeedQR encoding and wallet derivation unchanged.

The developer compared all 2,048 entries with the [BIP39 English list](https://github.com/bitcoin/bips/blob/master/bip-0039/english.txt). The apps include the words locally.

## Testing results

**R3.1 D1** passed 172 developer checks across 40 navigation paths in offline Chromium on Linux. Focused checks also covered keyboard selection, review resets and dice entry screens in Expert and Workbench. The collection links were checked in offline Chromium, including switching editions, canceling a switch from a private session and opening the local Broadcaster in a separate tab. The earlier independent Windows reports do not cover D1.

R3.1 received focused offline Chromium checks of hybrid notices and simulated tab returns in Expert and Workbench across all three editions. Broadcaster 0.1.1 received ten offline mock clipboard checks. The ZIP contents and hashes were checked separately. These were developer checks. No native Windows or real-funds approval is implied.

## Who audited what?

The independent Windows reports cover [R3](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/a7abedf7c2281b907d374be863c00f54fc3042f5/R3/windows/results/20261220T121225Z/REPORT.md) and [Broadcaster 0.1.0](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/03ee3c77374d2199cd17a58552f0387ce1bc8c37/Ethereum-Broadcaster/windows/results/20261220T121225Z/REPORT.md). Both reviews had incomplete coverage. The broadcaster review identified the clipboard issue corrected here.

[Previous R3 packages](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/4f197b7e4a10f761404bb6fdd7c198e1f6a76310/R3/downloads) · [Broadcaster 0.1.0](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/ec1d05efed367ced2d3050f1ef1539b1bde037ea/Ethereum-Broadcaster) · [Earlier developer results and audit history](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/0b140ccd0645473d56a5e8ca503342ff9831cfe7/README.md#who-audited-what)

The offline editions are based on the distributed application files. The original development source is unavailable. The software remains experimental.
