# Changes from S2.1.3 to the S2.1.4 draft

This version works through what S2.1.3 left open from the December 2026 audit: SSF-14, SSF-15, the two Ethereum Broadcaster findings and the cosmetic list (SSC). Each point was checked against the code before it was changed.

The wallet calculations, word lists, random number handling, dice conversions, SLIP39 code and signing code are the same as in S2.1.3. The pages still make no network requests and store nothing. For the earlier changes see the [S2.1.3 list](../SLIP39-S2.1.3-draft/CHANGES.md).

| Point | Change | Editions |
| --- | --- | --- |
| SSF-15 | The QR reader takes ordinary phone photos: PNG and JPEG up to 20 MiB, 8192 pixels per side and 50 megapixels, turned, with camera data, progressive JPEG, and light codes on a dark background. It first looks at a small copy, then at a larger one. It still checks the file type and size before it opens a picture, and still shows the words before it replaces your input. | all |
| SSF-14 | **Restore & verify** without a known address shows the addresses, but keeps exports, words and private keys closed until you tick "I have no trusted address to compare". | all |
| SSF-22, SSF-23 | Fixed in [Ethereum Broadcaster 0.1.2](../Ethereum-Broadcaster/0.1.2/). The Collection contains that version. The download link on the edition chooser points to it. | Collection, chooser |
| SSC-01 | B2 warns about unusual dice patterns, as B3 and B4 do. Two complete but different entries are named at once, and **Generate** stays off. B4 Expert explains a rejected roll record at Restore, and says from 50 rolls on that you can generate and that more rolls make a rejected record very unlikely. | see text |
| SSC-03 | A reference with a typing mistake is called "not a valid address". Before, the page said to check the backup. It still never counts as a match and still blocks exports. | all |
| SSC-04 | The recovery card has the worked public example. | B2 |
| SSC-05 | The chooser shows the right size for each ZIP. | All, Collection |
| SSC-06 | "Open preview" is now "Open SLIP39". HISTORY.txt says at the top that it is old. The wallet record has fields for the share length and for the shares needed in each group. The B2 record also asks about a separate passphrase backup. | all |
| SSC-07 | The chosen theme is kept when you open SLIP39 from a start page. | all |
| SSC-08 | After copying digital dice rolls the page no longer mentions a second entry that does not exist. | all |
| SSC-09 | Tool pages in the single packages have a **Start page** link. It asks before it leaves a private session. Two small links on the chooser are larger. | all |
| SSC-10, SSC-11 | Fixed in Ethereum Broadcaster 0.1.2. | Broadcaster |
| SSC-12 | Tool pages and edition start pages no longer link to the internet. One download link remains, on the edition chooser. | All, Collection |

## Not changed, on purpose

- SSC-01, last part: Wallet Lab picks a connection number with a tiny unevenness. It is not a secret.
- SSC-02: an Ethereum address that starts with `0X` instead of `0x` is accepted as the same address. All pages do this the same way.
- Wallet Lab keeps its own, stricter QR reader (2 MiB, simple pictures).

## Please review

- **One more tick at Restore.** People without a recorded address must tick a box to see exports or words.
- **Larger pictures.** Reading a 50 megapixel photo needs about 200 MB of memory for a moment. An older phone may refuse it. The page then says to enter the words manually.
- **Source code.** The script still changes finished, minified pages. Move the changes into the original source before a real release.

## Still open

- No outside security audit of this version.
- Not tested on Windows, macOS, iPhone, Android, with a screen reader or with physical hardware wallets. The QR photos in the tests were drawn by a computer, not taken with a camera.
