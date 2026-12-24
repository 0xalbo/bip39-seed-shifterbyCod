# Changes from S2.1.2 to the S2.1.3 draft

This version answers an audit of the D1 and S2.1.2 pages made for the owner in December 2026. The finding numbers (SSF) are from that audit. Each finding was checked against the code before it was changed.

The wallet calculations, word lists, random number handling, dice conversions and SLIP39 code are the same as in S2.1.2. The pages still make no network requests and store nothing. The Ethereum Broadcaster is byte for byte the same. For the earlier changes see the [S2.1.2 list](../SLIP39-S2.1.2-draft/CHANGES.md).

| Finding | Change | Editions |
| --- | --- | --- |
| SSF-01 Medium | **Restore SLIP39 shares** asks "Which kind of shares are these?" before it shows an address, whenever the shares could be a Split backup. Both kinds can have identical settings, so the page cannot find out by itself. The Split backup choice opens the right form with the first two shares filled in. Both share screens say what to write on the paper. | all |
| SSF-03 Medium | The recovery card has a new section, **Combine SLIP39 wallet shares**, and explains that both kinds look the same. B3 and B4 also print the SLIP39 address of the example shares. The wallet record has a line for the backup type. | all |
| SSF-04 Medium | Choosing another randomness source for SLIP39 asks before typed rolls are erased. S2.1.2 only mentioned this in the text. | all |
| SSF-05, SSF-08 | The dice help opens by itself when you choose dice rolls. Every wallet restored from dice says that a roll record has no error check, that Hybrid rolls open a different wallet and that you must compare an address. | all |
| SSF-06 | One rule everywhere: the words are the backup, and a kept roll record is a second copy of the wallet. "Do not keep a roll log" is gone. | all |
| SSF-07 | A rejected record now says **Add more rolls** and that two extra rolls are often needed. For 12, 15 and 24 words one extra roll can never be enough. | B4 Expert |
| SSF-13 | **Show passphrase** and **Hide passphrase**, as in B3 and B4. | B2 |
| SSF-16 | A roll file that is too large gives a message. | all |
| SSF-17 | The build script runs on Python 3.10 and later. It needed 3.13. The README says when ZIP checksums can differ. | build |
| SSF-18, SSF-24 | Wallet Lab stays closed until you tick a box and choose **Open Wallet Lab**. Every Wallet Lab screen has the same warning. | B2, B4 |
| SSF-19 | Revealed recovery words hide after three minutes, with a countdown and **Keep open longer**. | all |
| SSF-20 | Keyboard focus returns to a button after the Copy rolls panel closes or a timer hides something. | all |
| SSF-21 | In windows up to 590 pixels high, which includes high zoom, **Hide now** stays in the corner of the screen. | all |

The test scripts now end with an error code when a check fails. `tests/wallets.mjs` and `tests/wallets.py` compare wallets from every page with other libraries.

## Already fixed in S2.1.2

SSF-02, SSF-09, SSF-10, SSF-11 and SSF-12 concern the older D1 pages. D1 is unchanged. Use this version instead.

## Please review

- **One more question.** People with SLIP39 wallet shares that need any two shares of one group must now choose the kind of shares.
- **Words hide after three minutes.** Slow writers have to choose **Keep open longer**.
- **Source code.** The script still changes finished, minified pages. Move the changes into the original source before a real release.

## Still open

- SSF-14: comparing with a known address is offered but not required. The audit accepts this.
- SSF-15: very large, inverted or rotated QR photos are still not read. The page then says to type the words.
- SSF-22 and SSF-23 concern the separate Ethereum Broadcaster. It was not changed.
- The audit's cosmetic list was not worked through.
- No outside security audit of this version. Not tested on Windows, macOS, iPhone, Android, with a screen reader or with physical hardware wallets.
