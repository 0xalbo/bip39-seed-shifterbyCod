# Seed Shifter Broadcast 0.1.2

**Experimental. Use the built-in simulation only.** Open `Seed-Shifter-Broadcast.html` on a separate computer and choose **Try example**. It has no signed bytes and makes no network requests. Keep B4 offline. Never enter a recovery phrase or private key here.

This standalone companion reviews Ethereum transfers from signed hex, B4 signed JSON or an image of the final signed QR. The application contains a live submission path. Mainnet submission can spend real funds. Anyone with signed bytes can submit them. After confirmation the configured provider, PublicNode, can see your IP address and signed transfer. Provider access, balances, fees on chain, transaction inclusion and device compatibility are unverified. No real-funds approval.

## Changes from 0.1.1

These changes answer the audit of version 0.1.1 made in December 2026.

- **SSF-22.** The status line says "No network requests since this page was opened". It makes no claim about earlier visits. The browser asks before you leave while a transfer is on its way or its outcome is uncertain. Nothing is stored and nothing is sent again.
- **SSF-23.** A page in the background sends no signed bytes. The page checks this at the click and again after the network check. If it went to the background in between, the result is **Transfer not sent**. A click that is ignored for this reason now says so.
- The status line is announced to screen readers. This was not tested with a screen reader.
- The Cancel button in the confirmation no longer breaks its label.

Reading, checking and decoding transfers, the two fixed PublicNode addresses and the form of each request are unchanged.

## Limits

- Once the signed bytes have left, hiding or closing the page cannot stop them.
- Resetting the screen, replacing a result or starting another copy invalidates earlier copy messages. A clipboard write already in progress can still complete.
- **ETH-007 / EXTRA-02.** The filter refuses every input of exactly 32, 64 or 65 bytes, because it could be a hash, a private key or a lone signature. That includes valid transfers of these lengths, of both transaction types. Transfers with a real signature are longer.

## Tests

Run on 24 December 2026 on Linux. All network functions were replaced by local stand-ins. No provider was contacted and no transaction was sent.

- `npm test`: 144 of 144 (decoding, imports and the request sequence).
- `node tests/browser.mjs Chromium`: 57 of 57. The new checks for SSF-22 and SSF-23 fail on 0.1.1.
- The background state was simulated. Firefox, WebKit, Windows, Brave, Edge and screen readers were not tested with this version.

The standalone HTML includes the runtime and notices. To rebuild in a separate folder, run `npm ci --ignore-scripts` and `node build.mjs`. Compare both files in `dist/` with the included originals. `CHROMIUM=<path>` lets the browser test use an installed Chromium. Keep any testing isolated with external traffic blocked. Never submit a live transfer.
