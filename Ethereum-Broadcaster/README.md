# Seed Shifter Broadcast • 0.1.0 experimental companion

Open Seed-Shifter-Broadcast.html on a separate computer. Start with **Try example**. The example has no signed bytes and never contacts the network. Keep B4 on its own disconnected machine. This is an original interface to Ethereum JSON-RPC. It does not incorporate Etherscan source and is not affiliated with Etherscan. Nothing here forms part of the offline Windows audit.

The local reviewer accepts raw signed hex, B4 signed JSON and an image of B4’s final signed QR. It rejects intermediate device responses, unsupported transfers, metadata disagreements and incomplete input. It derives the sender, network, amount, beneficiary, fee cap and hash from the bytes. Compare all of them with the offline original. This does not check balances, nonce availability, chain state or inclusion. A valid signature does not prove the intended sender or recipient.

**Use the simulation only for now.** This build contains a real submission path. Final submission checks the chain and sends signed bytes to PublicNode on Ethereum mainnet or Sepolia. That provider sees the IP and signed payload. Actual connectivity, CORS for file URLs and device compatibility are unverified. Mainnet can move real assets. No real-funds approval. No seed phrase or private key belongs here. Anyone with the signed bytes can submit them. Never use an online computer for wallet secrets. No live requests, signers, devices or funds were used in the developer checks.

## Local checks

Developer checks used Linux, Node 24.22.3, Playwright 1.63 and an isolated browser context with local file allowlisting. All browser fetch calls were replaced before page scripts ran. WebKit used the route and socket guard without offline emulation because that setting blocks file URLs in this environment. Synthetic parser inputs use placeholder values without keys. Scripts, notices and package lock are included. The HTML contains all runtime code and notices. No npm installation is required to open it.

- 71 parser checks and 67 simulated transport checks passed. The first parser pilot rejected valid JSON due to an incorrect field count. This was corrected before the recorded run.
- 39 browser checks each in Chromium, Firefox and WebKit passed. Initial Firefox startup in the restricted sandbox stalled. A separate isolated run completed. The first Chromium and WebKit runs also passed and were repeated to write dedicated results.
- Rebuilding produced byte-identical HTML. No native Windows verification, live provider test or independent audit. No guarantee of operational safety.

Review code before running locally. To rebuild from source, use the pinned dependencies with npm ci --ignore-scripts, then npm run build. Run npm test. With the corresponding local Playwright engines installed, use node tests/browser.mjs Chromium WebKit Firefox in a separate test environment. Keep real network access blocked.
