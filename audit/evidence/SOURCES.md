# Sources and boundaries

## Shipped components

The 82 paths in [the original manifest](../../SHA256SUMS) include 75 under Notices. The [bundled notices](../../Notices/NOTICES.txt) provide the following claims. These declarations cannot by themselves tie each dependency to the bundled bytes.

| Lines | What the distributor identifies |
|---|---|
| 1, 3, 244, 269, 645, 1021 | Strict-mode jsQR modification, @bufbuild/protobuf 2.17.0 and EthereumJS common, rlp, tx, util 10.1.3. Partial source is included for EthereumJS. |
| 1397–1537 | @noble/curves and hashes 2.5.0, @scure/base 2.5.1, bip32, bip39 and btc-signer 2.5.0 |
| 1538–1923 | base64-js 1.5.1, buffer 6.0.3, eventemitter3 5.0.4, ieee754 1.2.1, jsqr 1.4.0, micro-packed 0.12.0, qrcode-generator 2.0.4, slip39-ts 0.1.13 and uncrypto 0.1.3 |
| 1924–2160 | Modified Ledger hw-app-eth 7.14.2 and hw-transport-webhid 6.36.0 at stated revision dd0dea64b58e5a9125c8a422dcffd29e5ef6abec. The notice describes differences between manifest and packaged license texts. No legal conclusion. |
| 2161–2438 | Trezor protocol and protobuf 10.0.1, Keystone registry ETH 0.23.2 and registry 0.7.1, cbor-sync 1.0.4 notice, buffer diagnostic adaptation |
| 2439 onward | SLIP39 fixtures and list, BIP39 vectors, Bytewords mapping, adapted MyEtherWallet 6.9.29 at stated revision ac7b45d3b265b158e7c1295ea12e40c62c9a329b |

The referenced strict QR source and Keystone reference directory are missing from the import. There is no complete lockfile, upstream revision verification or advisory assessment. The tests have a [separate Python dependency list](../tests/requirements.txt). It is independent of the shipped runtime.

## Standards and reference data

The [nine fingerprints](reference-sources.sha256) record public response bytes consulted or downloaded for the earlier review. The identifiers are aliases. The source documents are intentionally excluded. The list is provenance for the historical comparison. Fetching a specification or fixture file does not mean every example in it ran.

- `bip-32`, `bip-39`, `bip-44`, `bip-49`, `bip-84`, `bip-86` refer to [bitcoin/bips](https://github.com/bitcoin/bips) master files named bip-NNNN.mediawiki, using four digits.
- `english` refers to [bip-0039/english.txt](https://github.com/bitcoin/bips/blob/master/bip-0039/english.txt). The embedded copies were checked after joining with LF and adding a final LF. The SLIP-0039 comparison uses the similarly formatted list in shamir-mnemonic 0.3.0.
- `vectors` refers to [trezor/python-mnemonic vectors.json](https://github.com/trezor/python-mnemonic/blob/master/vectors.json).
- `eip55` refers to [ethereum/ercs ERCS/erc-55.md](https://github.com/ethereum/ercs/blob/master/ERCS/erc-55.md).

The [18 public reference pages](reference-pages.tsv) are paired with SHA-256 response hashes. The pages can change. No release archive or test data was sent to the sources. The Unciphered Randstorm primary link returned 404 in the earlier review and was excluded from the successful response list. This limits the historical comparison.
