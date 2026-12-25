# Changes from S2.1.5 to the S2.1.6 draft

Two layout mistakes, found when the owner tried S2.1.5 on their own computer. Nothing else changed. The wallet calculations, word lists, random number handling, dice conversions, SLIP39 code, signing code and texts are the same as in S2.1.5. For the fixes of the S2.1.4 audit see the [S2.1.5 list](../SLIP39-S2.1.5-draft/CHANGES.md).

| Problem | Now | Editions |
| --- | --- | --- |
| **Restore & verify:** after **Verify backup**, in a window wider than about 890 pixels, the form moved below the addresses and left a large empty space beside them. The page has one more line at the top since the SLIP39 link was added, and the layout rule did not count it. S2.1.1 already had this mistake. | The addresses are beside the form. In a narrow window they are below it, as before. | all |
| **Watch only** and **Explore addresses:** the note above the address list touched the list. | There is room between them. | all |

The addresses and the comparison were right before. Only their place on the page was wrong. The earlier tests looked for text that runs off the screen, not for empty space, so they missed it. The new test `tests/screens.mjs` checks the position of the result and looks for large empty spaces on the main screens. It fails on S2.1.5.

## Still open

The open points of S2.1.5 are unchanged:

- No audit by an outside person or company.
- The owner tried the main steps of B3 Lite and the Broadcaster example by hand on one computer. The automated tests did not run on Windows, macOS, iPhone or Android, in Safari, with a screen reader or with physical hardware wallets. The QR photos in the tests were drawn by a computer, not taken with a camera.
- The script still changes finished, minified pages. Move the changes into the original source before a real release.
