# Seed Shifter · R1 for Windows retesting

**[Download B2 Classic, B3 Lite and B4 Pro together](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1/downloads/Seed-Shifter-Flexible-Dice-R1-All.zip)** · 6.4 MB

This is the **Flexible Dice R1** collection. Extract it into a fresh local folder outside cloud sync. Disconnect from the network and open the extracted `index.html`. Look for **R1** on the edition page and in Expert or Workbench. The repository root still contains the original editions.

Experimental, unsigned builds for offline practice with disposable public examples only. Never use live recovery words, private keys, funds or devices. Do not sign or transmit transactions.

| Edition | Browse the tested files | Standalone ZIP |
|---|---|---|
| B3 Lite | [Recovery practice without Wallet Lab](Flexible-Dice/B3/) | [Download Lite](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1/downloads/Seed-Shifter-B3-Lite-R1.zip) |
| B2 Classic | [Earlier recovery interface](Flexible-Dice/B2/) | [Download Classic](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1/downloads/Seed-Shifter-B2-Classic-R1.zip) |
| B4 Pro | [Flexible dice creation and replay in Expert](Flexible-Dice/B4/) | [Download Pro](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1/downloads/Seed-Shifter-B4-Pro-R1.zip) |

## Independent Windows audit

**[Open the Windows auditor prompt](WINDOWS-AUDITOR.md)** · [Report template](windows/RESULTS-TEMPLATE.md) · [Offline verification](windows/Verify-R1.ps1)

[Application commit](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/a7a49654663b54a4d977cce6be1fd4705f494e8b) · [SHA-256 values](downloads/SHA256SUMS.txt) · [Developer test report](downloads/Seed-Shifter-R1-Report.md) · [Test results](evidence/results/) · [Tests and patch scripts](evidence/) · [Evidence ZIP](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/a7a49654663b54a4d977cce6be1fd4705f494e8b/R1/downloads/Seed-Shifter-R1-Tests-and-Changes.zip)

The developer recorded 672 passing assertions for the new fixes on Flexible Dice R1 and 648 on the separate [Themes R1 comparison package](downloads/Seed-Shifter-Themes-R1-All.zip). Themes uses the earlier fixed-roll workflow. Keep its results separate. The report lists the broader regression coverage, browser conditions and limits. Windows testing and independent retesting are pending.

The tested ZIPs and the browser-ready files in [Flexible-Dice](Flexible-Dice/) are byte-matched. The optional [folder checker](downloads/Check-Codex-R1.html) identifies 19 HTML pages and the three inner ZIPs locally. A digest identifies bytes. It cannot authenticate the publisher or guarantee safety.
