# Seed Shifter Broadcast 0.1.1

**Experimental. Use the built-in simulation only.** Open `Seed-Shifter-Broadcast.html` on a separate computer and choose **Try example**. It has no signed bytes and makes no network requests. Keep B4 offline. Never enter a recovery phrase or private key here.

This standalone companion reviews Ethereum transfers from signed hex, B4 signed JSON or an image of the final signed QR. The application contains a live submission path. Mainnet submission can spend real funds. Anyone with signed bytes can submit them. After confirmation the configured provider, PublicNode, can see your IP address and signed transfer. Provider access, balances, fees on chain, transaction inclusion and device compatibility are unverified. No real-funds approval.

## Changes and limits

- Resetting the screen, replacing a result or starting another copy invalidates earlier copy messages. A clipboard write already in progress can still complete.
- **ETH-007 / EXTRA-02.** The existing filter refuses 32-, 64- and 65-byte inputs to avoid accepting possible hashes, private keys or isolated signatures. An unusually short synthetic legacy transaction is exactly 32 bytes. It is intentionally refused before review, even though a general decoder can parse it. The restriction remains unchanged.

Ten developer checks with simulated clipboard responses passed on the rebuilt HTML. No real clipboard, provider or transaction was used. The independent Windows report covers version 0.1.0 only.

The standalone HTML includes the runtime and notices. To rebuild in a separate folder using the pinned dependencies already cached locally, run `npm ci --offline --ignore-scripts` and `node build.mjs`. Compare both files in `dist/` with the included originals. Keep any testing isolated with external traffic blocked. Never submit a live transfer.
