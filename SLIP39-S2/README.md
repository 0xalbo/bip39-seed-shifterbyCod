# Seed Shifter · SLIP39 S2 preview

**Experimental offline practice only.** Use disposable examples on a disconnected computer. Never enter a real backup, connect a hardware wallet, sign, broadcast or fund a test wallet.

## Downloads

| Package | ZIP | Browse |
| --- | --- | --- |
| B2 Classic, B3 Lite and B4 Pro | [All three editions](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2-preview/SLIP39-S2/downloads/Seed-Shifter-R3.1-D1-SLIP39-S2-All.zip) | [Edition folders](Flexible-Dice/) |
| All three plus the separate, unchanged Ethereum Broadcaster | [Full collection](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2-preview/SLIP39-S2/downloads/Seed-Shifter-R3.1-D1-SLIP39-S2-Collection.zip) | [Unpacked collection](Flexible-Dice/) |
| B3 Lite | [Download Lite](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2-preview/SLIP39-S2/downloads/Seed-Shifter-B3-Lite-R3.1-D1-SLIP39-S2.zip) | [B3 files](Flexible-Dice/B3/) |
| B2 Classic | [Download Classic](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2-preview/SLIP39-S2/downloads/Seed-Shifter-B2-Classic-R3.1-D1-SLIP39-S2.zip) | [B2 files](Flexible-Dice/B2/) |
| B4 Pro | [Download Pro](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/slip39-s2-preview/SLIP39-S2/downloads/Seed-Shifter-B4-Pro-R3.1-D1-SLIP39-S2.zip) | [B4 files](Flexible-Dice/B4/) |

Check the ZIP against the [SHA-256 checksums](downloads/SHA256SUMS.txt). Extract to a fresh local folder outside cloud sync. Disconnect from the internet and open the extracted `index.html`. If you cloned the branch, open `SLIP39-S2/Flexible-Dice/index.html`. Look for **S2** on screen.

## Using S2

- Choose **SLIP39 wallet → Create SLIP39 → Physical dice · rolls only** to use your own rolls. S2 requires at least 50 fair independent rolls for 20 words or 100 for 33 words. A count alone cannot prove randomness.
- **Digital dice** uses device randomness. **Hybrid** adds a fresh device draw. Hybrid rolls alone cannot reproduce the wallet.
- **Legacy tools → SLIP39** lets you look up words and reverse a shift on one share at a time. A shift provides no security. Use **Restore SLIP39** for wallet recovery and **Split backup** for the earlier BIP39 Entropy EN v1 profile.
- The dice conversion is specific to Seed Shifter S2. Anyone with the rolls and layout can reproduce every share. The passphrase determines which wallet opens. Check a known address at its exact path. See the [replay details](Flexible-Dice/B3/START-HERE.txt).

## Developer results

The [S2 test record](TEST-RESULTS.txt) covers offline Linux Chromium checks. Each edition passed the same 45 Trezor recovery vectors, including 15 valid and 30 invalid cases. Six physical-dice cases matched a Python reference calculation. Nine generation and recovery cases and six original BIP84 checks passed.

These results cover the developer checks only. S2 has no independent security review, native Windows validation or physical Trezor test. Historical results inside the ZIPs apply to their original versions.

[Previous S1 preview](../SLIP39-S1/) · [Original main branch](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/main)
