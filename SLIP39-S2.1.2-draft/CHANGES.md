# Changes from S2.1.1 to the S2.1.2 draft

The wallet calculations, word lists, random number handling and SLIP39 code are the same as in S2.1.1. The pages still make no network requests and store nothing. The Ethereum Broadcaster is byte for byte the same.

Corrected on 22 December 2026: the first upload had softened the Wallet Lab warning. The strict warning is back, and the ZIP checksums changed.

Finding numbers refer to the S2.1.1 audit report. New shared code is in `build/module.js`, new styles are in `build/style.css`, and every edit to the old pages is in `build/build.py`.

| Finding | Change | Editions |
| --- | --- | --- |
| F-01 | A question appears before the logo, Back, browser Back, Clear session, Return to demo or a restart button erases an unchecked backup or typed rolls. Reload uses the browser's own question. The 15-minute clearing never waits for an answer. | all |
| F-02 | **Check your written copy** compares what you type with the words or share. It names the wrong word by number. Addresses appear after the check or after **Skip for now**. | all |
| F-03 | The Seed Shifter dice method now suggests 53, 65, 78, 91 or 102 rolls, so fewer than 1 in 1,000 records is rejected. A rejected record stays on the page and can be extended by one roll. The result stays evenly distributed. | B4 Expert |
| F-04 | Address comparison ignores outer spaces and accepts a bc1 address in capitals and a 0x address in one letter case. Mixed-case bc1 and a wrong EIP-55 checksum are still refused. | BIP39 in B2, SLIP39 in all |
| F-05 | Roll files that start with a byte order mark can be imported for SLIP39. | all |
| F-06 | Short dice records: the page says that device randomness was mixed in and that the words are needed. | B4 Expert |
| F-07 | **Restore BIP39 words** has the format **Dice rolls from this app** for complete records of 55, 67, 80, 92 or 105 rolls. Other lengths point to B4 Pro Expert. | B2, B3, B4 Workbench |
| F-08 | **Copy rolls** for SLIP39 asks first, copies digits only and offers a selected field when the browser blocks copying. | all |
| F-09 | Words and shares in capital letters are accepted. | all |
| F-10 | Spaces and line breaks around a pasted public key are ignored. | all |
| F-11 | Shares and rolls stay visible for three minutes with a countdown and **Keep open longer**. They still hide on tab change and **Hide now**. | all |
| F-12 | Leftover test instructions ("outside this exercise") are gone. The warnings say that Wallet Lab has had no outside audit and to leave it closed. "Do not sign or connect devices" applies everywhere. The low-contrast label is fixed. | B2, B4 |
| F-13 | Keystore files with a 16- to 32-byte salt, a 0x address or no address can be opened. An unsupported file and a wrong password give different messages. | B2, B4 |
| F-14 | All pages name one version. START-HERE is one short page, older notes moved to HISTORY.txt. The wallet record has fields for SLIP39 groups, passphrase and dice count. | all |
| F-15 | In part. `build/build.py` rebuilds every page from the released S2.1.1 pages. The original source is still missing. | all |

## Please review

- **Longer display.** Shares stay visible for three minutes instead of 30 seconds. That is easier to copy, but gives others more time to look.
- **One more click to clear.** Clear session asks first while a backup is unchecked. Hide now still works at once.
- **Source code.** The script changes finished, minified pages. Move the changes into the original source before a real release.
- **Steps before addresses.** People who only want addresses now need one more click, **Skip for now**.

## Still open

- No outside security audit.
- Not tested on Windows, macOS, iPhone, Android, with a screen reader or with physical hardware wallets.
- Some QR photos are still not read: very large, inverted or rotated by a photo tag.
- SLIP39 shares with an iteration exponent above 6 are refused with a message.
- The Wallet Lab word fields still need lowercase words.
