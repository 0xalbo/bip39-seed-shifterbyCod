# Seed Shifter 2.5.0 PC · R1

**B2 Classic · B3 Lite · B4 Pro**  
Developer corrections and offline regression results · 20 December 2026

**Use Flexible Dice R1** for the most recent B4 dice conversion options. The separate **Themes R1** download preserves the older workflow with fixed roll counts. Both include the light and dark theme choices, launcher and three individual ZIPs. Download one collection and extract it to a new local folder outside cloud sync. Open index.html offline. Check the R1 label in the launcher, edition selector and Expert or Workbench. The edition ZIPs are optional copies.

These are experimental, unsigned packages for disposable public examples only. Avoid live wallet material, signing, devices, transfers or real funds. Keep the earlier files separate. Original application packages, audit reports and GitHub were left alone.

## What changed

| Finding | Affected screens | Result |
|---|---|---|
| PC-01 | All six Expert and Workbench forms in each package | File import checks a replacement before applying it. A failure preserves both fields and blocks generation. Choose **Keep current entries**, edit a field or import a valid replacement. Clearing and editing cancel late reads. |
| PC-02 | Flexible Dice · B4 Expert | **Clear & rehearse recovery** offers **Dice rolls** as well as words, hex and binary. It opens an empty form without enabling private-key inspection in the shortcut. Mixed device randomness still requires the original words. |
| PC-03 | Flexible Dice · B4 Expert | The second entry shows a count until it matches a nonempty first record. |
| PC-04 | All Expert and Workbench forms | A UTF-8 text file can start with one byte order mark. Malformed, repeated and embedded markers still fail. Existing byte limits and allowed roll characters remain in effect. |
| PC-05 | All Expert and Workbench forms | Closing the full-secret QR hides its underlying disclosure. A hidden session resumes with recovery material, Legacy input and results, and generated backup words concealed. Use the relevant Show or Reveal button to view them again. |
| PC-06 | Flexible Dice · B4 Expert | The 99-roll, 24-word literal-digits replay now gives a specific weak-seed warning, including the shortfall. Replay uses the exact record. Never pad it. |
| PC-07 | All Expert and Workbench forms | Displayed negative shifts now use the same ASCII hyphen as typed input. The required field has a linked hint and example. |

PC-02, PC-03 and PC-06 belong to controls specific to Flexible Dice B4 Expert. The other editions retain their original feature sets. Changes targeted the interface, validation and session handling. No dice conversion algorithm, seed derivation rule or signing code was changed. Hide remains a screen cover. Anyone can resume and explicitly reveal values. Use Clear session when leaving. Interface checks cannot establish secure erasure.

## Developer test results

All tests below used the application bytes from the rebuilt packages. The 1,320 new assertions cover repeated cases across editions and packages. Other rows cover overlapping workflows and should not be added to this count.

| New assertions | Flexible Dice R1 | Themes R1 |
|---|---:|---:|
| PC-01 and PC-04 · physical and hybrid inputs, malformed UTF-8, size limits, failed reads, reuse, cancellation, replacement and Clear | 382/382 | 384/384 |
| PC-02, PC-03 and PC-06 · both recovery routes, counter states, identity control limits and roll thresholds | 26/26 | Feature absent |
| PC-05 · demo, private, resume, QR, generated words, explicit reveal and Clear | 150/150 | 150/150 |
| PC-07 · signed text, input validation, accessibility metadata and narrow screens | 114/114 | 114/114 |
| **Total** | **672/672** | **648/648** |

| Regression coverage | Flexible Dice R1 | Themes R1 |
|---|---:|---:|
| Workbench restore and identity checks | 268/268 | 266/266 |
| Address and path rows matched to reference libraries | 194/194 | 194/194 |
| Watch only checks | 102/102 | 102/102 |
| Watch only rows matched | 363/363 | 363/363 |
| Word lists and shift checks | 426/426 | 426/426 |
| Dice to English word reference comparisons | 37/37 | 30/30 |
| B4 flexible dice assertions | 239/239 | Feature absent |
| Split and combine, 12-word public example | 90/90 | 90/90 |
| Import and delayed file cases | 42/42 | 42/42 |
| Printable guide layouts | 24/24 | 24/24 |
| Launch and theme views on three browser engines | 114/114 | 114/114 |
| Session coverage | 19 pages, 43 storage samples | 19 pages, 43 storage samples |

The B4 flexible dice suite retained 235 existing checks and made four prior observations into assertions. The rejection tests now require preservation and blocked generation. QR and resume tests now require concealment and deliberately reopen the panel before the next interaction. Timed import tests wait for completion where preserving identical earlier digits could otherwise produce false passes. The comparison checker identified both R1 folders and rejected a mixed set.

Six earlier developer suites passed against Flexible Dice R1 using offline interception of packaged bytes. They covered 48 word-entry cases, 24 create and restore cases, 74 flexible dice cases, 34 other form checks, 88 B4 layout combinations and one public demo link. The historical tests require later features and were run only on Flexible Dice. Full assertions and versioned results are in the evidence download.

## Integrity and limitations

Both packages were regenerated twice from the archived inputs with identical SHA-256 values. All 257 combined checksums and all 83 per-edition checksums matched in each collection. Each edition ZIP matched its extracted tree. Each launcher's 252 displayed file and ZIP digests were checked independently. All 19 HTML pages in each package passed the inline hash checks. Each collection had 21 changed paths and 237 unchanged paths, counting nested ZIPs and manifests.
 
The test environment used Linux with Chromium 153.0.8010.12 for workflows. Startup and theme layouts were also checked with Firefox 155.0 and WebKit 26.6. Firefox initially failed to start in a read-only process sandbox. The successful rerun used a separate process with browser offline mode and local-only requests. WebKit offline emulation blocked the inert local control as well as the app. With that emulation off and nonlocal page requests blocked, both packages passed the WebKit launch checks. The blocked runs and control observations are retained. No real clipboard or hardware access, transactions, secrets or broadcasts were used.

The baselines are the archived copies previously audited for the B2/B3/B4 project. The Windows desktop was unavailable. This update does not establish which exact files are on that computer. The original development source was unavailable, so the included patch scripts rebuild from pinned distribution archives. No Project Aegis application or results are included. Native Windows and Brave, actual printing, hardware behavior, professional independent review, and safe use with real funds remain unverified.

## Suggested independent retest

1. Compare SHA-256 with the supplied record. Extract into separate local folders and check the R1 identity offline. Use only public examples.
2. On Windows Brave and Edge, try invalid replacements after two matching disposable entries. Check that both survive, generation is blocked and Keep current entries works. Try single and double byte order marks and repeat with Clear during a pending load.
3. On Flexible Dice B4 Expert, compare the two recovery paths. Check the empty, partial and equal counters and the 99 versus 100 roll warning boundary. Confirm the shortcut stays free of key inspection.
4. Close a Legacy QR by Escape and Close. Try Hide and Resume with Restore, Legacy and a displayed public backup. Confirm that explicit actions are needed to show values again, then clear the session.
5. Verify keyboard access, ASCII negative shifts, 100–200% zoom and print preview. Report only app hashes, browser versions, steps and sanitized outcomes. Keep personal paths, words, rolls, addresses and keys out of reports.

## File identifiers

The original input and R1 combined archive are listed with the inner ZIPs for each collection. SHA-256 can identify file bytes and cannot by itself establish publisher authenticity.

### Flexible Dice

| Download or input | SHA-256 |
|---|---|
| Original Flexible Dice | `51ae093b7d66e8f9f5f479f0587b394b5b85d773b85f8c067108f280c44abb4e` |
| Seed-Shifter-Flexible-Dice-R1-All.zip | `a41c6554b4d078de5c8ae1e8cedfd08812fc0cd9ce9750c4517489722781ad0e` |
| Seed-Shifter-B2-Classic-R1.zip | `391d4afa14b9b9828aebc798cd6a9a6420d1b78d2f976a99c117701d6068f260` |
| Seed-Shifter-B3-Lite-R1.zip | `0ddf952ed43422b990028d14455c96db31805a8a4c887506f7a96bee6bd0badb` |
| Seed-Shifter-B4-Pro-R1.zip | `6f012501c2afb52ebbef7ba2bd07efa987fd0a96f65f9ff5e5c2b21ee5f2f79b` |

### Themes

| Download or input | SHA-256 |
|---|---|
| Original Themes | `a52f08c999773821ee72640b57893ebc0fd7176a888915e5a0a96ce251d5677a` |
| Seed-Shifter-Themes-R1-All.zip | `14a94227858c7db2c3abb466562102d7f0273e1cb8fdbdd97eee8a5925573aac` |
| B2/Classic.zip | `67b1707e0d04c202b653aacbf80d7be40a27ba8cfbec284cf3802417cd59d51d` |
| B3/Lite.zip | `f964cd14cce1136630d142fdf82a32a05fa58e24d0e8e5fbd4722c1b9c66f388` |
| B4/Pro.zip | `82d04a7d56431fb002f33410ca5657a373e4f71bdc47465017337a60d3d63b74` |
