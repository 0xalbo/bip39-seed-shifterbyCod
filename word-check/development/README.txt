Seed Shifter | Offline English word check
Experimental B2 Classic, B3 Lite and B4 Pro

Unzip the complete collection into a new folder. Open index.html locally,
choose an edition, then choose Restore & verify and English mnemonic.
You can also open B4/release/expert.html directly. Use only disposable
public examples on a disconnected PC. Keep your original files separate.
This kit contains changes and developer test records, not a security audit.

What changed
  Word checks cover six pages, Expert and Workbench in each edition.
  The helper runs inside the existing JavaScript closure with the bundled
  2,048-word list and the application's original checksum validator.
  Visible fields can show up to five completions for a two-letter or longer
  prefix. Pick a suggestion by click or Tab and Enter. Unknown words are
  kept editable. The form stays blocked until the whole phrase is valid.
  No word is changed automatically, stored in an added log or sent online.
  The existing application still checks the phrase on submission.
  B2 and Wallet Lab require lowercase, as before. The other B3 and B4
  phrase fields also accept ASCII capitals. Each form retains its allowed
  word counts. BIP39 passphrases and other input formats are separate.
  A checksum cannot establish identity. Independently compare known full
  addresses at the correct paths. Use only unfunded disposable examples.

Rebuild
  Start with Seed-Shifter-Dice-Replay-All.zip
  SHA-256 36a3459efd3afda8130f0e3fc9c4268247f8d28d13b3753e625861f806b80b2e
  python -B build.py Seed-Shifter-Dice-Replay-All.zip out

  Python 3.12.14 and zlib 1.3.2 produced the supplied artifacts. Compressed
  bytes may differ with another zlib. Do not disable Python assertions.
  out/packages contains the collection and the three standalones.
  out/app contains all extracted files. build.py verifies the input hash,
  single-occurrence anchors, reversible JavaScript changes, content security
  hash pins, internal manifests and archive identity before writing.
  This is a modification of the previous portable distribution. It cannot
  establish the provenance of the original development source.

Developer test records in results/
  Built and tested offline in headless Chromium 156 on Linux. Python
  Playwright 1.62.0, embit 0.8.0, pypdf 6.21.4 and OpenSSL with keccak-256.
  Test scripts use disposable public fixtures and intercepted document
  routes. No physical devices, signed transactions or broadcasts.
  These checks do not certify real-world use or validate native Windows.

  To repeat from the top of this kit with the dependencies installed,
  replace ALL with out/packages/Seed-Shifter-Word-Check-All.zip and B4
  with out/packages/Seed-Shifter-B4-Pro-Word-Check.zip below. ORIGINAL
  means the prior Seed-Shifter-Redesigned-All.zip used by the theme tests.
  Its expected SHA-256 is in checks/theme_checks.py.

  python -B checks/check.py ALL
  python -B checks/other_forms.py ALL
  python -B checks/flows.py out/packages
  python -B checks/ian.py B4
  python -B checks/keys.py B4
  python -B checks/public-demo.py ALL
  python -B checks/single-entry.py B4
  python -B checks/row.py B4
  python -B checks/dice-screen.py B4
  python -B checks/layout.py B4
  python -B checks/theme_checks.py ALL ORIGINAL

