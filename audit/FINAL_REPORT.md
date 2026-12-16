# Seed Shifter 2.5.0 PC · Auditor's final report

**Recommendation — NOT READY for real funds.** Preserve the experimental, disposable-only restriction. All 82 supplied files match the repository, but the publisher, originating build and supported hardware remain unverified. Recovery screens can overstate what was checked. A correct mismatch warning still leaves actions available that could encourage reuse of an unintended result.

This report closes the three-round review of the supplied artifact and records subsequent repository checks. It is an auditor's assessment. No release candidate has joint approval or source-level certification. The [independent PR #2 retest](RETEST.md) verifies selected recovery behavior only in a separately generated review fixture.

**Subsequent package review.** [Experimental PC Build 1](EXPERIMENTAL_1.md) reproduced the seven reviewed outputs and passed the scoped checks. Conflicting first-run guidance and build identification remain open. Direct local startup was blocked by browser policy.

## 1. Exact scope

| Item | Identity or result |
|---|---|
| Repository | [0xalbo/bip39-seed-shifterbyCod](https://github.com/0xalbo/bip39-seed-shifterbyCod) |
| PC import reviewed | [9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd) |
| Original input | Seed-Shifter-2.5.0-PC.zip · 1,137,437 bytes · SHA-256 `3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458` |
| Contents | 82 unique entries, 3,481,859 uncompressed bytes, CRC checks successful. Six HTML pages, START-HERE and 75 notice/source entries. |
| Git comparison | Compared every ZIP entry to the corresponding file and Git blob. The four extra paths are .gitattributes, .gitignore, README.md and SHA256SUMS. [Results](evidence/release.json) |
| Complete original source and build | Unavailable in the imported revision. No standalone HTML comparison or optional online relay assessment. |
| Historical R2.2 experiment | Separate unsigned ZIP, SHA-256 `99e0cddbc32d6702711dffe67830788e0ddf83ad61416fadc22aeca55c7e08ae`. No implementation commit. Excluded from this branch. |
| Developer review build | [PR #2 at `c74bc287`](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02/development) · seven in-memory outputs. The later Build 1 ZIP is assessed separately. |

The checkout preserves the original release. Its hashes identify the exact artifacts. The same entity can supply both an artifact and its checksum, so matching those values cannot prove the publisher.

## 2. What each round established

1. **Baseline.** Targeted static review, controls and public-output comparisons recorded five product concerns and three evidence gaps. Four parallel AI reviewers addressed randomness, recovery, browser behavior and historical comparisons. The coordinator also checked identities, arithmetic and public outputs.
2. **Historical interface experiment.** An isolated copy explored clearer wording, comparison feedback, row defaults and share records. A second reader challenged the first draft. The next iteration corrected additional QR wording and partial-match ambiguity. The overlay changed six entries and left 76 identical. No entropy, derivation, share algorithm or signing change was intended. These observations are evidence about the experiment alone.
3. **Fresh review.** Two new AI reviewers inspected the experiment without reading earlier conclusions first. The coordinator was aware of prior work. Replaying recorded changes reproduced that experimental ZIP. This could not establish an original source build. The fresh review recorded B01–B03. [Control comparison](evidence/historical-controls.json)
4. **Repository follow-up.** The auditor verified the exact upload against Git, ported the safe tests to the original release and ran them again. This matters because the initial Round 3 descriptor, QR and pair exercises targeted R2.2. The new records identify original file hashes. Further tests covered both incorrect-reference positions and keyboard navigation, adding C01. The [developer](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772868679) independently confirmed the original baseline and missing build inputs.

The reviewers share a model family. The work provides separate checks, not ten independent external audits. The referenced master specification was absent. No line-by-line source assurance, complete adversarial test campaign or professional certification is claimed.

## 3. Every finding and disposition

The [permanent register](FINDINGS.md) records per-item evidence, confidence, requirement, impact, requested change, acceptance criteria, developer response and remaining uncertainty. Severity describes consequence. The three informational gaps block assurance without alleging a specific exploit.

| ID | Severity | Affected scope | What remains |
|---|---|---|---|
| [A01](FINDINGS.md#a01) | INFORMATIONAL | PC origin | BLOCKED. No authenticated publisher record. Launcher omits the guide's verification limit. |
| [A02](FINDINGS.md#a02) | INFORMATIONAL | Source and distribution | BLOCKED. Original source, build, master, dependency proof and standalone equivalence unavailable. |
| [A03](FINDINGS.md#a03) | MEDIUM | Creation and recovery | OPEN. One and two trusted matches share one success message. Recording and QR guidance differ from the two-address card. |
| [A04](FINDINGS.md#a04) | LOW | Shares and settings | OPEN. Original size defaults to two and set/member record fields are missing. |
| [A05](FINDINGS.md#a05) | LOW | Wallet Lab text | OPEN. Unicode-equivalent passphrases can identify the same wallet. |
| [A06](FINDINGS.md#a06) | MEDIUM | Launcher | OPEN. Hardware names precede disclosure of simulation-only testing. |
| [A07](FINDINGS.md#a07) | LOW | Session controls | OPEN. Ordinary hiding permits password-free resume. Lab exit differs. |
| [A08](FINDINGS.md#a08) | INFORMATIONAL | Windows and devices | BLOCKED. The documented native operating environment was not qualified. |
| [B01](FINDINGS.md#b01) | MEDIUM | R2.2 only | VERIFIED exclusion only. The auditor's added no-sign rule conflicts with the existing example prompt. |
| [B02](FINDINGS.md#b02) | MEDIUM | Original and R2.2 | OPEN. CSV and word-reveal controls remain available on mismatch. |
| [B03](FINDINGS.md#b03) | LOW | R2.2 only | VERIFIED exclusion only. One row remains selectable despite a two-record prompt. Set-label origin needs explanation. |
| [C01](FINDINGS.md#c01) | IMPROVEMENT | Original, follow-up | OPEN. Keyboard focus returns to the document body on Back from Restore. |
| [C02](FINDINGS.md#c02) | LOW | Original, follow-up | OPEN. Raw Restore modes retain word spacing advice. |
| [C03](FINDINGS.md#c03) | MEDIUM | Experimental Build 1 | OPEN. First-run restrictions conflict with the linked guide and launcher. |
| [C04](FINDINGS.md#c04) | IMPROVEMENT | Experimental Build 1 | OPEN. The visible version and flag match the original. |

The [fixture results](RETEST.md) include 55/55 developer tests replayed on the updated head, separate comparisons across four forms and 48 independently exercised share recoveries. The original dispositions above continue to apply to the distributed PC release.

No critical or high-severity software defect, theft, wrong derived address, unsafe signature or failure of the device RNG was demonstrated. This is a bounded statement about observed evidence.

## 4. Trust model and sensitive flows

The intended setup assumes a trustworthy distribution, clean offline operating system and browser, no untrusted observers or extensions, private input and an independent wallet record. A compromised host could see sensitive material before or after any local transformation. Disconnection does not make the host trustworthy or prevent local authorization.

- **Creation.** Device draws, physical entries or both feed width-specific transformations. The result is encoded as English BIP39. Its checksum is deterministic. Repeat entry checks transcription. Neither adds entropy.
- **Recovery.** Mnemonics, exact bits, QR or converted shares enter browser controls. Passphrase and derivation settings select a wallet. Workers calculate public rows. A valid checksum, a matching rehearsal and a match against an independently recorded address are different claims. Check two full addresses at exact paths and separately verify script, account, network and passphrase requirements.
- **Sharing.** BIP39 Entropy EN v1 applies a single extendable SLIP-0039 group to 16 or 32 bytes, threshold two with two or three members, iteration exponent one and an empty SLIP passphrase. The BIP39 passphrase is separate. A native SLIP wallet can produce a different result. Splitting requires fresh device randomness even after physical input. Keep labels and settings private and separate from words.
- **Legacy and export.** A signed index offset modulo 2,048 is reversible. The identity offset is possible. It supplies no encryption. Numeric conventions must be recorded. A mnemonic QR carries sensitive material. Public descriptors and account keys reveal activity. Screenshots, downloads, clipboard history and print spools outlive the page.
- **Authorization.** Expert exposes mainnet options and private child display. Workbench advertises Sepolia signing and mainnet preview. Watch only exposes public inputs. Some common library methods remain bundled. UI differences do not prove removal of all other code. Anyone holding a signed transaction may submit it elsewhere. No signing, broadcast, private export or hardware approval was tested.

## 5. Entropy analysis

At lines 1341–1342 and 5449 of both full editions, the device wrapper requests 16, 20, 24, 28 or 32 bytes from Web Crypto. Checks include the returned array, an unchanged trailer, selected zero and repeating patterns and bounded recent history. These can catch certain faults. They also condition accepted values. Even ideal draws can preserve the four-byte sentinel with probability 2⁻³². A finite health check cannot certify future unpredictability. No direct Math.random call was found in the sampled search. That observation cannot establish correct OS initialization.

For independent fair rolls, subtract one per face and interpret the ordered sequence as a base-six integer. For width E and roll count n, put N = 6ⁿ, M = 2ᴱ and q = floor(N/M). Accepting only integers below qM and reducing modulo M gives q accepted representatives per output. A rejected batch requires an independent new batch. The [integer model](evidence/math_checks.txt) agrees with the independent static review.

| E bits | Minimum fair rolls | App rolls | q | Whole-batch rejection |
|---:|---:|---:|---:|---:|
| 128 | 50 | 55 | 18,470 | 0.00286223% |
| 160 | 62 | 67 | 9,361 | 0.00281469% |
| 192 | 75 | 80 | 28,466 | 0.00331986% |
| 224 | 87 | 92 | 14,427 | 0.00459925% |
| 256 | 100 | 105 | 43,873 | 0.00116698% |

If each independent roll's largest probability is bounded by p, the raw min-entropy lower bound is −n log₂ p. For p = 0.20, the bounds at 55 and 105 rolls are only 127.706 and 243.802 bits. After acceptance with probability A, an upper bound on a single output's probability is min(1, q pⁿ/A). Real dice independence, bias and secrecy remain unmeasured.

Digital dice reject byte values 252–255. The 252 ideal accepted inputs give exactly 42 representatives per face. The device remains the only source. Hybrid mode takes a full device draw before physical entry and XORs equal widths. Uniformity follows if one operand is uniform and independent of the other given available observations. Equal operands instead collapse to one output. Width is not doubled. A deterministic toy frequency example gave χ² ≈ 3.9002 on five degrees of freedom despite being reproducible by construction.

Optional library randomization, transport identifiers and signing behavior were inspected selectively, without exhaustive reachability or failure analysis. QR request UUID and hardware channel selection are separate from wallet entropy. Raw imports have no established strength from width alone. No separate coins, automatic passphrase or Seed XOR backup generator was identified.

## 6. Reproducible results on the original

| Evidence | Outcome and limit |
|---|---|
| [Inventory](evidence/release.json) and [browser](evidence/browser.json) | Five launcher links resolve. Six style and three script digests match the embedded policies. Six BIP39 and four SLIP-0039 list copies matched their respective reference digests. |
| [Public outputs](evidence/public_vectors.json) | 38 two-row cases each on Expert and Workbench plus one Watch only case, 77 total. All agreed. Cases repeat across editions. |
| [Bitcoin descriptors](evidence/reopen.json) | Eight distinct public descriptors checked across two editions, 16 fresh imports and 32 address comparisons with embit. Checksums, BIP84 account payload, selected receive/change rows and two legacy demos agreed. |
| [QR](evidence/qr_public.json) | Eight local PNG imports across both formats, two lengths and two editions. Prior text stayed until confirmation. Identity remained unverified without references. |
| [Shares](evidence/shares.json) | Sixteen reference-generated pair imports restored public examples. This tests conversion into the app, not the app's own split randomness. |
| [Comparison states](evidence/comparison_states.json) | Both wrong-reference positions across both editions. Mismatch shown, actions enabled. Editing removed old results and actions. A new correct comparison succeeded. |
| [User interface](evidence/interface.json) and [keyboard](evidence/navigation.json) | One and two references reproduce A03. Both blank forms fit one simulated page each on Letter and A4. No document overflow in 18 narrow-view measurements. All 95 sampled exposed controls had nonempty computed names. Back focus requires review. |

The [test guide](tests/README.md) maps commands to evidence and distinguishes the historical UI record. The suite uses public fixed examples and fresh synthetic data only. Integrated outputs exercise BIP39, derivation, secp256k1, Bitcoin encoding and EVM checksumming. They do not exhaustively validate every hash, HMAC, PBKDF2, Keccak, Taproot, Base58Check, Bech32 or Bech32m operation or rare failure. Browser checks used Linux Chromium with memory-fulfilled routes. No unexpected routed page requests were recorded on those paths. No browser-wide network, logging or erasure guarantee follows.

## 7. Comparison and remaining work

The original review consulted [18 public sources](evidence/reference-pages.tsv) and [standards and attribution records](evidence/SOURCES.md). COLDCARD and Jade illustrate why physical input procedures must be identified precisely. SeedSigner and Passport have different optical and recovery boundaries. Trezor, Ledger and BitBox02 describe device-specific trust assumptions. Ian Coleman's standalone converter shares browser-host dependence. Web Crypto and libsodium illustrate the distinction between source quality and bounded sampling. No direct hardware ranking or live competitor tests were performed.

Milk Sad, the Trust Wallet report, Android initialization, historical vanity generation, COLDCARD incidents and Ledger dependency and signing reports support separate checks of platform initialization, release provenance and each randomness consumer. They do not establish an analogous defect in this release. One Randstorm source was inaccessible. Incident reproduction and real-wallet investigation were outside scope.

The [coverage matrix](COVERAGE.md) identifies untested areas. The [decision log](DECISIONS.md) explains rejected alternatives. Start with [release provenance and recovery feedback](REMEDIATION_PLAN.md). Require an exact source and candidate revision, authenticated build inputs, independent reproduction, device-specific evidence and a fresh comparison of the delivered candidate. The [handoff](HANDOFF.md) sets the retest protocol. No existing backup should be discarded or migrated on the strength of this work.
