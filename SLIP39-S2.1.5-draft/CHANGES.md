# Changes from S2.1.4 to the S2.1.5 draft

Five separate AI reviewers audited S2.1.4 and Ethereum Broadcaster 0.1.2 on 24 and 25 December 2026. They worked independently, each on one area, without seeing the earlier audit reports first. This is **not** an audit by an outside person or company. Every finding was checked against the code before anything was changed.

Result: no High finding, two Medium (one in the instructions, one in the Broadcaster), the rest Low or notes. No wallet calculation was wrong and no way was found to read secrets from outside the page.

The wallet calculations, word lists, random number handling, dice conversions, SLIP39 code and signing code are the same as in S2.1.4. The pages still make no network requests and store nothing. For earlier changes see the [S2.1.4 list](../SLIP39-S2.1.4-draft/CHANGES.md).

## Fixed

| Finding | Problem in S2.1.4 | Now | Editions |
| --- | --- | --- | --- |
| E-01 Medium | The backup steps never said to write down the passphrase, address type or path. No app page said that a lost passphrase means a lost wallet. | START-HERE has these steps and names the wallet settings record. The result pages say it for BIP39 and SLIP39, and that the copy check does not cover the passphrase. The B2 card says it too. | all |
| C-1 to C-6, one Medium | See [Ethereum Broadcaster 0.1.3](../Ethereum-Broadcaster/0.1.3/README.md). | The Collection contains 0.1.3 and the chooser links to it. | Collection, chooser |
| B-01 Low | Typed dice could be lost without a question: importing a file, pasting something else, or leaving a restore with typed rolls. | The page asks first. A wrong paste leaves the rolls as they were. | all |
| B-02 Low | A QR code with the whole secret and the words of Split backup shares stayed open without a time limit. | They close after three minutes, like shown words, with **Keep open longer**. | all |
| B-03 Low | A mistyped 1…, 3…, m…, n… or 2… address was reported as a problem with the backup. | It is called "not a valid address". For 0x addresses the mismatch message says to compare your typing first. | all |
| B-04 Low | Pressing Esc several times on "Screen hidden" closed the notice and left an empty page. | The notice stays until you choose **Resume** or **Clear session**. | all |
| B-05 Low | Phones may hide the page while you choose a photo. The dialog then closed and dropped the photo. Found by reasoning and simulated. | The dialog waits for the photo. Words stay hidden meanwhile. | all |
| B-06 note | The copy check refused right copies written as "1 - word", "(1) word", "#1 word" or with a final full stop. Split backup refused numbered lists. An empty picture was called too large. | Accepted, or named correctly. | all |
| D-01 Low | A damaged key file without an address could open another account without a word. | The page says that such a file cannot be checked and that you must compare the address. | B2, B4 |
| D-02 Low | Recovery words or a private key pasted into a watch-only field stayed readable there, with a general error. | The field is emptied and the page says why. | all |
| D-03 Low | **Send Offline** with a private key accepted a token contract as the receiver of ETH. | Refused, as in the other transfer form. | B2, B4 |
| D-04 note | A bare public key does not say its address type. | The result says that the type is your choice. | all |
| E-02 Low | START-HERE gave wrong hiding times for dice rolls and Split backup. | Text corrected, and B-02. | all |
| E-03 Low | Replaying SLIP39 dice with another share layout opened another wallet without a warning. | The page has a field for the known first address. Without one it says "Wallet identity unconfirmed". | all |
| E-04 Low | The B2 record had no place for a legacy shift. The card did not mention the 1,024-word list. | Added. | record B2, both all |
| E-05 Low | Little room to write a long address on the settings record. | The two address fields have two lines of 6.2 mm each. | all |
| E-06 note | Several outdated texts: edition table for B2, number of files, pointers, step names. The card said nothing about dice records. | Corrected. | see text |
| A-02 Low | After restoring from dice the page did not say which word count and rule it used. | It does, and says that other tools use other rules. | all |
| A-03 note | B2 did not say that a third share may exist after a 2 of 2 recovery. | Same note as B3 and B4. | B2 |
| Own finding | In WebKit, the engine of Safari, QR pictures could not be read when the page was opened from disk. | The page hands the picture over in another way. Tested in WebKit on Linux, not in Safari. | all |

A-01 is the same as B-03.

## Not changed, on purpose

- The copy check compares words in order and ignores the numbers you write next to them. A list numbered 2 to 25 still matches.
- A single changed letter case in a 0x address is not recognized as a typing mistake. B3's main page has no code for that check. It is never accepted as a match.
- Other lines on the settings record are 4.9 mm high, so that it stays one page.
- A few small helper functions are in pages that do not use them. They do nothing there.
- Wallet Lab still cancels a signing when you change to another tab. The page says so.
- A broken random source that returns the same believable block every time cannot be noticed when a page asks only once. 14 other kinds of broken sources were refused.

## Please review

- **More questions.** The page now also asks before typed dice rolls are replaced or left at Restore.
- **Longer instructions.** START-HERE has six backup steps instead of four.
- **Source code.** The script still changes finished, minified pages. Move the changes into the original source before a real release.

## Still open

- No audit by an outside person or company.
- Not tested on Windows, macOS, iPhone, Android, with a screen reader or with physical hardware wallets. The QR photos in the tests were drawn by a computer, not taken with a camera.
