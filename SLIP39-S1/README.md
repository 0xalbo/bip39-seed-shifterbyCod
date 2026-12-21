# Seed Shifter · SLIP39 preview S1

B2 Classic, B3 Lite and B4 Pro now offer **SLIP39 wallet** alongside their existing BIP39 tools. The S1 preview is a separate build of R3.1 Design 1.

**Experimental offline practice only.** Use disposable examples. Never enter a real Trezor backup, fund an example, sign, connect a device or broadcast. For a real Trezor backup, use the device’s own backup check.

## Downloads

| Package | ZIP | Browse files |
| --- | --- | --- |
| All three editions | [Download all three](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s1-preview/SLIP39-S1/downloads/Seed-Shifter-R3.1-D1-SLIP39-All.zip) | [Edition folders](Flexible-Dice/) |
| All three plus the separate, unchanged Ethereum Broadcaster | [Download full collection](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s1-preview/SLIP39-S1/downloads/Seed-Shifter-R3.1-D1-SLIP39-Collection.zip) | [Full collection](Flexible-Dice/) |
| B3 Lite | [Download Lite](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s1-preview/SLIP39-S1/downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39.zip) | [B3](Flexible-Dice/B3/) |
| B2 Classic | [Download Classic](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s1-preview/SLIP39-S1/downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39.zip) | [B2](Flexible-Dice/B2/) |
| B4 Pro | [Download Pro](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s1-preview/SLIP39-S1/downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39.zip) | [B4](Flexible-Dice/B4/) |

1. Check your ZIP against [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract to a fresh local folder outside cloud sync. Keep the folder structure intact.
2. Disconnect from the internet. Open the extracted ZIP’s `index.html` in a clean browser profile. If you cloned this branch, open `SLIP39-S1/Flexible-Dice/index.html` instead of the repository root.
3. Choose **SLIP39 wallet** on an edition and confirm the practice restriction. Choose **Create SLIP39** or **Restore SLIP39**. Use **Split backup** for the older BIP39 Entropy EN v1 profile.
4. Check the first address against an independent record at the same path. A different passphrase can open a different wallet without an error. Clear your session when finished.

[Developer test results and limitations](TEST-RESULTS.md) · [Original D1 files](../R3.1-D1/) · [Original branch](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/main)
