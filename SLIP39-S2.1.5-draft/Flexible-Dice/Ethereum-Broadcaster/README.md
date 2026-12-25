# Seed Shifter Broadcast 0.1.3

**Experimental. Use the built-in simulation only.** Open `Seed-Shifter-Broadcast.html` on a separate computer and choose **Try example**. It has no signed bytes and makes no network requests. Keep B2 and B4 offline. Never enter a recovery phrase or private key here.

This standalone companion reviews Ethereum transfers from signed hex, signed JSON of B2 or B4, or a photo of the final signed QR. The application contains a live submission path. Mainnet submission can spend real funds. Anyone with signed bytes can submit them. After confirmation the configured provider, PublicNode, can see your IP address and signed transfer. Provider access, balances, fees on chain, transaction inclusion and device compatibility are unverified. No real-funds approval.

## Changes from 0.1.2

These changes answer a new audit of version 0.1.2 by separate AI reviewers, made in December 2026.

- **C-1.** Going to the background during the network check now stops the attempt for good. In 0.1.2 a transfer could still leave when you came back in time. There is also a **Stop, do not send** button. It works until the signed bytes leave.
- **C-2.** In the confirmation, Submit ignores clicks in the first 0.8 seconds. On some window sizes a double click on the button before it could land on Submit.
- **C-3.** The page remembers, until you reload or close it, which transfers it already tried to send. If you review one again, it says so. It asks before it removes the hash of an uncertain transfer.
- **C-4.** "No automatic retry" now reads "This page does not retry". See Limits.
- **C-5.** NOTICES.txt and the built-in notices name the download address of the source code of each included library.
- **C-6.** The confirmation starts at its heading, also in small windows. Larger photos of the signed QR can be read. Texts no longer say that only B4 signs.

Decoding, the two fixed PublicNode addresses and the form of each request are unchanged.

## Limits

- Once the signed bytes have left, nothing on this page can stop them.
- The page sends a transfer once. If the connection breaks at that moment, the browser itself may repeat the request. Firefox and Chromium did this in tests. The bytes are identical, so the transfer cannot be paid twice.
- Before the network check, the browser may send the provider a short permission request (CORS preflight). It holds no transfer data.
- Resetting the screen, replacing a result or starting another copy invalidates earlier copy messages. A clipboard write already in progress can still complete.
- **ETH-007 / EXTRA-02.** The filter refuses every input of exactly 32, 64 or 65 bytes, because it could be a hash, a private key or a lone signature. That includes valid transfers of these lengths, of both transaction types. Transfers with a real signature are longer.

## Tests

Run on 24 and 25 December 2026 on Linux. All network functions or addresses were replaced by local stand-ins. No provider was contacted and no transaction was sent.

- `npm test`: 144 of 144 (decoding, imports and the request sequence).
- `node tests/browser.mjs Chromium`: 71 of 71. The background state is simulated there.
- Firefox 162, by a separate script that is not included: five signed test transfers, five network failures, real switching to another tab and leaving the page during the check. Nothing signed was sent after a switch or after leaving.
- Double clicks in 14 window sizes in Chromium: Submit was never pressed.
- WebKit, Safari, Windows, phones and screen readers were not tested with this version.

The standalone HTML includes the runtime and notices. The source, the build script and the tests are in [the repository](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/slip39-s2.1.5-draft/Ethereum-Broadcaster/0.1.3) and in the separate Broadcaster ZIP. The Collection holds only the page, this file and the notices.

To rebuild in a separate folder, run `npm ci --ignore-scripts` and `node build.mjs`. Compare both files in `dist/` with the included originals. `CHROMIUM=<path>` lets the browser test use an installed Chromium. Keep any testing isolated with external traffic blocked. Never submit a live transfer.
