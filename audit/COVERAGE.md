# Coverage · Seed Shifter 2.5.0 PC

Target commit `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. Each status applies only to the named property and paths. **Reviewed** means static inspection. **Partially reviewed** means important branches remain. **Verified** means the narrow, reproducible check met its expectation. **Requires correction** points to a documented concern. **Blocked** identifies missing inputs. **Untested** means no direct result. **Not applicable** identifies an absent feature or an external system. A verified example cannot establish release safety.

## A · Cryptography and randomness

| Property | Status | Evidence and boundary |
|---|---|---|
| English wordlist and checksum mapping | Verified | [Release](evidence/release.json) and [vectors](evidence/public_vectors.json). Six embedded English copies, 12, 15, 18, 21 and 24-word public examples. No other language qualified. |
| Generation from new entropy, manual validation and malformed data | Partially reviewed | Examined entry screens and bundled paths. Positive word, exact hex and binary examples. No exhaustive negative parser suite or generation from each source. |
| Device CSPRNG and source failure handling | Partially reviewed | Web Crypto use and local filters inspected. No platform assurance, injected failure coverage or empirical randomness claim. |
| Digital dice and physical sampling | Verified | [Ideal integer model](evidence/math_checks.txt). Uniform accepted preimage counts conditional on uniform independent inputs. No real dice or button generation trial. |
| Hybrid independence | Partially reviewed | Model checks a fixed XOR argument and identical-input dependence. The host receives both operands. Actual independence unverified. |
| Manual and empty BIP39 passphrases | Requires correction | NFKD equivalence and spacing behavior reproduced. Wallet Lab overstates uniqueness. A05. |
| Deterministic addresses and paths | Verified | Cases 1–38 per full edition and the Watch only example. Selected Bitcoin branches, EVM paths and one custom path. |
| Primitives, extended keys, checksums, Taproot | Partially reviewed | Integrated output comparisons, BIP84 account payload and independent descriptor checks. No exhaustive individual primitive, rare derivation failure, timing or nonce proof. |
| Coins, automatic passphrases and separate Seed XOR backups | Not applicable | No such generators identified in this PC interface. Hybrid XOR is distinct from threshold backup. |

## B · Backup and recovery

| Property | Status | Evidence and boundary |
|---|---|---|
| Creation, record and recovery instructions | Requires correction | A03, A04. Inspected creation defaults without creating a real wallet. Record and card differ from screen guidance. |
| Reference entry and wrong wallet warnings | Requires correction | A03, B02. [Public UI comparisons](evidence/interface.json) and [both wrong slots then correction](evidence/comparison_states.json). No proof of trust in user-supplied records. |
| Numeric Standard and byte Compact SeedQR image import | Verified | [Eight PNG imports](evidence/qr_public.json) at supported lengths, both full editions. Explicit confirmation before replacement. |
| Text and share QR, QR production, optical transfer | Partially reviewed | Disclosure and format prompts inspected. No external scan, end-to-end QR export or physical camera. |
| Threshold recovery and multi-part backups | Verified | [Sixteen pair conversions](evidence/shares.json) into the app under the specified profile. Correctly recorded profile and size only. |
| Share creation, readback and reverse interoperability | Partially reviewed | Inspected pair checks, readback and separate passphrase guidance. No app-produced shares validated on a second implementation. |
| Incomplete, mixed or mislabelled backups | Untested | No systematic missing, corrupted or mixed-share corpus. Correct-case success cannot resolve this question. |
| Legacy shift and numeric conventions | Partially reviewed | Two public demos and [modular inverse model](evidence/math_checks.txt). Numeric modes, signed boundaries and two-QR workflow not exhaustively exercised. |
| Independent reopen and long-term recovery | Partially reviewed | [Fresh public descriptor contexts](evidence/reopen.json). No spending authority restored, long-term storage, external wallet or physical restart trial. |
| Prior-version backup portability | Blocked | No authenticated older release set, migration corpus or source compatibility policy. |

## C · Privacy and offline operation

| Property | Status | Evidence and boundary |
|---|---|---|
| CSP, launcher and offline public workflows | Verified | Six pages, nine inline digests, five relative links, no extra intercepted requests on recorded flows. Browser services outside the page remain unmeasured. |
| Secret handling and storage | Partially reviewed | DOM, worker and cleanup paths sampled. [Literal scan](evidence/browser.json) of storage and network names is limited. Heap, swap, OS services and crash retention untested. |
| Session controls and user-visible guarantees | Requires correction | A07. Ordinary marker returned after Resume, disappeared after Clear. Virtual time sampled near 595, 605 and 905 seconds. |
| Clipboard, downloads and logging | Partially reviewed | Warnings and export paths inspected. No clipboard write, credential export, log capture, saved downloads or forensic study. |
| Printing | Partially reviewed | Ordinary input hidden in emulated print. Both blank forms rendered one simulated page on A4 and Letter. Share print, spooling and printer caches untested. |
| Camera, file inputs and navigation | Partially reviewed | QR dialog and normal PNG input, fresh route, manual lab exit tested. Late camera callbacks, JPEG, permission revocation, background suspension, tab switching and history cache untested. |
| Native local-file operation | Blocked | A08. Browser policy denied file navigation on this Linux host. |

## D · Wallet functions and edition boundaries

| Property | Status | Evidence and boundary |
|---|---|---|
| Bitcoin receive and change, mainnet and testnet | Verified | Sample BIP44, 49, 84 and 86 rows. Descriptor reopen used mainnet. No balance, scan-limit, fee or chain-state verification. |
| Ethereum and EVM profile identity | Partially reviewed | Address index, account index and four-level examples. Output alone cannot establish chain, token or intended network. |
| Watch only and edition boundaries | Partially reviewed | Public examples and descriptor imports, observed menus, shared code inspected. UI differences do not prove physical removal of all unused methods. |
| Wallet Lab transaction, ETH and ERC-20 review accuracy | Untested | Menus inspected only. No transaction-level validation of recipient, network, fees, token metadata, nonce, gas or signed bytes. |
| Signing confirmation, software accounts and V3 keystore | Untested | No unlock, signing, private child-key display, device authorization or broadcast. B01 is limited to historical guidance. |
| Ledger, Trezor and Keystone claims | Requires correction | A06. Simulated status documented later. A08 blocks hardware validation including animated transport and interruptions. |
| Optional online relay | Not applicable | Excluded from the PC ZIP. No claim about its safety or functionality. |

## E · Software engineering

| Property | Status | Evidence and boundary |
|---|---|---|
| Architecture, code quality and maintainability | Partially reviewed | Targeted minified HTML, workers and notices. No source-wide review, full flow proof or line coverage metric. |
| Dependencies, toolchain and reproducible build | Blocked | A02. [Attribution inventory](evidence/SOURCES.md). Original locks, patches, source and standalone artifact unavailable. |
| Error handling and regression tests | Partially reviewed | Normal mistakes, reference transitions and public imports. No exhaustive fault, fuzz, mutation, injection or concurrency suite. No original developer suite supplied. |
| Release integrity | Verified | Exact archive, working files and original Git blobs match. A01 blocks publisher assurance. |
| Browser compatibility | Blocked | A08. One Linux Chromium configuration with request interception. |
| Documentation accuracy | Requires correction | A03–A07 and B02. See [the register](FINDINGS.md) for exact scopes. |

## F · Product and usability

| Property | Status | Evidence and boundary |
|---|---|---|
| Presentation and visual clarity | Partially reviewed | Sampled horizontal overflow at 360 and 1280 CSS pixels and print page counts. Six further public views had zero document overflow at 320, 360 and 400 px. No comprehensive visual, theme or high-zoom review. |
| Accessibility | Partially reviewed | [Navigation](evidence/navigation.json). All 95 sampled interactive nodes had names at 320 px. Six views had one visible H1 each. Browser Back left focus on the body after Restore in both full editions, C01. No name-quality, assistive technology or WCAG conformance assessment. |
| Navigation, destructive actions and user guidance | Partially reviewed | Home, Restore, public exploration, manual Hide and Clear sampled. No complete keyboard, cancellation, confirmation or interruption matrix. |
| Beginner safety, warnings and expert controls | Requires correction | A03–A07, B02. No user study. Usability impact is assessed risk. |
| Historical R2.2 record instructions and sign prompts | Requires correction | B01 and B03 only if the experiment is reused. [Separate comparison](evidence/historical-controls.json). |

No authoritative source correction or release candidate was available for independent retest at baseline. The historical R2.2 experiment is outside this checkout.

## G · Independent review fixture, PR #2

The sections above describe the original release. The following results apply only to [c74bc28707675d72cfd0e614925e7b4af6782c02](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02). [Scope, counts and limitations](RETEST.md).

| Area | Status | Evidence and exclusions |
|---|---|---|
| Artifact identity | Verified for the two review manifests | [Replay](evidence/retest/replay.json). No source or publisher assurance. |
| Recovery and public lookups | Verified for selected paths | [Four flows](evidence/retest/comparison.json), 80 comparisons. Control availability only. No secret disclosure, download, signing or device action. |
| Share interchange | Verified for the sampled English entropy profile | [48 recoveries](evidence/retest/shares.json) and 68 rejected attempts across selected conditions. The original set size and record source are external information. |
| Guidance and passphrase examples | Verified for sampled states | [Labels and guidance](evidence/retest/guidance.json). C02 also reproduced against the original. No user study. |
| Keyboard and session | Partially reviewed | [Six focus checks and three session paths](evidence/retest/focus.json). Real assistive technology, native visibility and active wallet drafts remain untested. |
| Windows, permissions and physical peripherals | Blocked | Same limitations as A08. No new release archive. |

## H · Experimental PC Build 1

[Package evidence and exact revision](EXPERIMENTAL_1.md). Verified the ZIP identity, extraction, internal hashes, byte-identical rebuild and seven previously reviewed outputs. Five launcher links, Watch only, four independent auditor suites and the developer tests passed with offline intercepted documents. C03 requires correction and C04 requests clearer build identification. Direct file navigation was blocked by managed Chromium. Native Windows and physical configurations remain untested.
