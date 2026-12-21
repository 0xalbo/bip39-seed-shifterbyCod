# SLIP39 S1 developer test results

**Scope** — Experimental offline practice in B2 Classic, B3 Lite and B4 Pro. The [five ZIPs](downloads/SHA256SUMS.txt) are the tested artifacts. The [baseline](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/4060f5ce48dbbc33cc26a96dc3c24122706eea71) and historical reports remain unchanged. Older test notes inside the packages cover earlier versions.

## Offline checks on freshly extracted ZIPs

Linux, headless Chromium 153, Playwright 1.63.0, Node 24.22.3, Python 3.12.14, shamir-mnemonic 0.3.0 and embit 0.8.0. Browser contexts were offline with external requests blocked. The [sanitized console record](CHROMIUM-RESULTS.txt) begins with the Node, Python and Playwright versions. Only public fixtures and disposable examples were used.

| Recovery in Expert | Valid cases with both expected addresses | Invalid cases rejected | Total |
| --- | ---: | ---: | ---: |
| B2 Classic | 15/15 | 30/30 | 45/45 |
| B3 Lite | 15/15 | 30/30 | 45/45 |
| B4 Pro | 15/15 | 30/30 | 45/45 |

The same 45 public vectors were used for each edition in the full collection. The [Trezor fixtures](https://github.com/trezor/python-shamir-mnemonic/blob/master/vectors.json) had Git blob ID `d98c387aa1feb32ca9e6e4410cff870dfc6fb358`. For valid fixtures the Python reference reconstruction matched the fixture secret. The browser's first two Bitcoin BIP84 receive addresses matched those derived by embit from that secret at account 0, indices 0 and 1. Each invalid fixture produced an error with no addresses.

### Generation and recovery

All nine cases passed. The Python reference combined the generated shares and embit derived both addresses. The browser also restored the wallet from a threshold subset in reverse order and compared the first address with its recorded value. Tests covered empty and nonempty passphrases, including spaces, and checked share concealment on Hide and Resume.

| Distribution and screen | B2 Classic | B3 Lite | B4 Pro |
| --- | --- | --- | --- |
| Full collection · Expert | 20 words, single | 33 words, 3 of 5 | 20 words, 2 of 3 groups |
| Standalone · Workbench | 33 words, 2 of 2 groups | 20 words, 2 of 3 | 33 words, single |
| Three editions · Expert | 20 words, 3 of 5 | 20 words, 2 of 3 | 33 words, 2 of 3 |

The B4 groups required 2 of 3, 1 of 1 and 3 of 4 shares respectively. The B2 groups required 3 of 4 and 2 of 3. The reference check used the first and last threshold subsets for each combination of required groups.

### Other checks

- Original public BIP39 example at the first BIP84 address passed in Expert and Workbench in each edition, 6/6.
- B3 Expert produced no delayed result after Hide interrupted generation. Collection links, standalone shortcuts, switching from Create and Restore, and rejection of a one-word entry passed in all three editions.
- All five ZIP hashes, archive integrity and extracted file comparisons passed. The unpacked Flexible-Dice folder matches the full collection.
- Earlier testing of these same files in Linux Firefox 155 passed the 45 cases in B3 Expert. The initial sandboxed browser launch failed before the test page opened. The subsequent offline run completed. Firefox coverage was limited to B3.

## Limits

This is developer testing. No physical Trezor, native Windows, live wallet, signing, broadcasting or independent security review was involved in these S1 checks. Results cover the tested configurations only. No real-funds use is approved.

Generation uses device randomness and creates extendable 20- or 33-word shares with iteration exponent 1. Restore supports original and extendable shares with exponents 0–6 and exactly the required share and group counts. The passphrase may be empty or up to 50 printable ASCII characters. A wrong passphrase can still yield valid addresses. Always distinguish the native SLIP39 workflow from the older BIP39 Entropy EN v1 split profile.
