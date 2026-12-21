# Seed Shifter · S2.1 preview

**Experimental offline practice only.** Use disposable examples on a disconnected PC. Never enter real wallet data, connect a device, sign a transaction, broadcast or fund a test wallet.

## Downloads

| Package | ZIP | Browse |
| --- | --- | --- |
| B2 Classic, B3 Lite and B4 Pro | [Download all three](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2.1-preview/SLIP39-S2.1/downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1-All.zip) | [Edition folders](Flexible-Dice/) |
| All three and the separate, unchanged Ethereum Broadcaster | [Full collection](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2.1-preview/SLIP39-S2.1/downloads/Seed-Shifter-R3.1-D1-SLIP39-S2.1-Collection.zip) | [Unpacked collection](Flexible-Dice/) |
| B3 Lite | [Download Lite](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2.1-preview/SLIP39-S2.1/downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39-S2.1.zip) | [B3 files](Flexible-Dice/B3/) |
| B2 Classic | [Download Classic](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2.1-preview/SLIP39-S2.1/downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39-S2.1.zip) | [B2 files](Flexible-Dice/B2/) |
| B4 Pro | [Download Pro](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2.1-preview/SLIP39-S2.1/downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39-S2.1.zip) | [B4 files](Flexible-Dice/B4/) |

Check the ZIP against the [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract into a new folder outside cloud sync. Disconnect from the internet and open the extracted `index.html`. From a branch checkout, open `SLIP39-S2.1/Flexible-Dice/index.html`. Look for **S2.1**.

## Legacy tools in Expert and Workbench

1. Choose **BIP39** or **SLIP39**. Use one SLIP39 share at a time.
2. Select **Words ↔ numbers** to convert within that list without shifting. Keep the default 1–2048 or 1–1024 range unless your record starts at 0. Enter words or list numbers and choose **Convert**.
3. To apply or reverse a shift, use **Restore / Disguise** instead. Choose the operation, enter the signed shift and select **Reveal result**.
4. Choose **Copy words** or **Copy numbers**, then **Confirm copy**. For numbers, select a numbering range first. If the browser blocks copying, use the selected text in the manual copy field.

Clipboard history and sync can retain copies after a session ends. Shifting provides no security. Conversion preserves word order and cannot repair a failed check or turn a BIP39 phrase into a SLIP39 backup.

[Focused developer test results](TEST-RESULTS.txt) · [Previous S2 preview](../SLIP39-S2/) · [Original main branch](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/main)
