# Windows audit inventory · Flexible Dice R2 · v2

Use this scope with the [auditor prompt](../WINDOWS-AUDITOR.md) and a working copy of [COVERAGE.csv](COVERAGE.csv). There are 46 case groups and **361 assigned rows**. Rows identify responsibilities across editions and browsers. One row can require several observations. A row count alone says nothing about quality or success.

| Edition | Assigned rows |
|---|---:|
| B2 Classic | 116 |
| B3 Lite | 117 |
| B4 Pro | 128 |

The scope includes the collection launcher and each edition's launcher, Expert, Workbench, Watch only, recovery card and wallet record. Use both Brave and Edge on Windows. Test each edition against its own extracted standalone copy and compare with the combined copy. After confirming byte equality, exercise detailed scenarios once per assigned row and smoke-test the other launch path. Record the entry point. **Both** creates two distinct rows per browser, one for Expert and one for Workbench. **Package** denotes a static review with no runtime verdict. Keep signing, keys, devices and other restricted operations static only.

Check the specified behavior wherever supported. Record the absence of a control as a fact and compare it with the edition's promises. Test any additional supported controls you discover. Keep those findings in a separate inventory in EVIDENCE.md. Never omit an assigned row. Do not copy passes between applications or browsers, or turn a partial run into a pass.

| ID | Editions | Surface | Required checks |
|---|---|---|---|
| SRC-01 | All | Package | Check each edition's standalone ZIP, its extracted tree, bundled licenses, documentation, hashes, version labels and agreement with the combined copy. Report missing source, dependency versions or provenance separately. |
| SRC-02 | All | Package | Read the packaged HTML and inline logic, including generated code. Map inputs, validation, state transitions, error handling, output and cleanup. Check that script/style policy hashes and offline resource boundaries agree with the files. Identify what could not be reviewed. |
| SRC-03 | All | Package | Trace sensitive data through the UI, browser storage, history, URL, logs, permissions, clipboard, QR, downloads, idle and print paths. Review dependency use and documented limitations. Separate source observations from live observations. |
| SRC-04 | All | Package | Review gates for key inspection, export, Wallet Lab, signing, device and account features. Verify availability against edition claims. Keep restricted operations static only and record runtime exclusions. Never infer safe signing or device interoperability. |
| ZIP-01 | All | Launcher | Test the collection and the standalone ZIP from fresh extractions. In each edition open every local link, return, and exercise menu, word list, comparison, download names, saved ZIP hashes and theme carry-over. Confirm each local target and build label. |
| WIN-01 | All | Launcher | Repeat offline file launch under a Windows path with spaces and non-ASCII characters. Check local navigation, reload, Back/Forward, focus and errors. Distinguish browser policy or filesystem blocks from application failures. |
| WIN-02 | All | All pages | Inspect every page and dialog at narrow, tablet and desktop widths including 320 and 1280 CSS px. Exercise each offered theme including system and contrast, keyboard-only navigation, visible focus, labels and Windows Narrator where available. Record clipping, inaccessible controls and contrast issues. |
| WIN-03 | All | All pages | Test browser zoom at 100%, 125%, 150% and 200% and vary Windows display scaling separately where possible. Check sticky headers, forms, dialogs, error text, long results and print previews. Record actual viewport and scale combinations. |
| NET-01 | All | All pages | Across startup, public examples, invalid inputs and session exit, record sanitized counts for page exceptions, unexpected requests, permission prompts, persisted state and history. Distinguish blocked attempts from no observed attempts. Check a fresh offline restart. |
| GUIDE-01 | All | Recovery card | Check page labels, instructions and public reference paths where supplied. Preview A4 and Letter, check legibility, clipping and unexpected content. B2 uses blank forms. Cancel without printing. |
| GUIDE-02 | All | Wallet record | Check blank fields, network/path labels and edition differences. Check A4 and Letter previews, cancel and return. No personal or live information should appear. |
| WATCH-01 | All | Watch only | Load the built-in public BIP84 example. Compare full receive and change paths and addresses against independently prepared public references. Test account, first index, count, page navigation, boundaries and Clear. |
| WATCH-02 | All | Watch only | Use public account data only. Check supported account-key and descriptor formats, checksum, network, script and branch mismatches, out-of-range and malformed numeric fields, edits and stale-result removal. Check available public QR and public-only export controls. |
| MODE-01 | All | Both | Check public demo, private practice acknowledgment, blank start, mode switching, Cancel, Return to demo, deep links and navigation. Verify data stays in the intended mode and stale results disappear. |
| MAKE-01 | All | Both | Create disposable examples for 12, 15, 18, 21 and 24 words using every offered source, including device, physical, digital and hybrid. Check consent, passphrase repeat, rejection, cancel, displayed lengths, hide, one-time backup and rehearsal. |
| MAKE-02 | All | Both | Test valid, invalid, repeated, mismatched and partial rolls, keypad, undo, paste, review, 30-second masking, copy cancellation and restart. Check the fixed counts 55, 67, 80, 92 and 105 where applicable. Investigate source-unavailable handling by review or safe simulation only. |
| WORDS-01 | All | Both | Verify all 2,048 English entries against an independently sourced list. Check both numbering conventions, word-only mode, partial typing, suggestions, duplicate or unknown words, punctuation, spaces, paste, invalid length and checksum. Ensure suggestions never silently substitute a word. |
| REST-01 | All | Both | Exercise English words, hex and binary with valid, malformed and incomplete public samples for each supported length. Recheck mnemonic checksums, leading zeros, passphrase consent, exact case/spacing, Unicode normalization and remasking. |
| REST-02 | All | Both | Independently compare reference outputs for supported Bitcoin profiles including BIP44/49/84/86 and Ethereum address/account/legacy profiles. Include testnet where offered, nonzero account, change, first index and counts. Record the reference implementation/version and agreement counts. |
| REST-03 | All | Both | Test zero, one and two known references, matched and mismatched pairs, path selection, formatting, comparison-source labels, re-entry after failure and changes after success. A failed trusted pair requires a fresh trusted pair. Check withheld reveals and exports without using private-key controls. |
| EXP-01 | All | Both | Exercise Explore with the built-in sample, supported public account inputs and public demo words. Check path display, branch, range, pagination, error recovery, stale rows and public-only output. Keep private keys and account unlocks out of the test. |
| SPLIT-01 | All | Both | Rehearse splitting and recombining disposable 12- and 24-word examples where supported. Exercise reversed 2-of-2, every 2-of-3 pair, transcription checks, missing, duplicate and mixed-set entries, warnings, reset and Clear. Compare in memory. |
| SPLIT-02 | All | Both | Check any advanced two-QR rehearsal, required randomness acknowledgment, local image import, cancellation and single-share print preview. Use only disposable examples. Keep QR contents and shares out of reports. |
| SHIFT-01 | All | Both | Check disguise and restore in words, numbered and labelled forms, 1–2048 and 0–2047. Check reversible round trips, zero, identity, wrap, signed limits, ruler, shortcuts, bad characters, correction consent, checksum warnings and output clearing. |
| QR-01 | All | Both | Check supported text and QR encodings, standard and compact SeedQR at 12 and 24 words, other lengths and numbering independence. Test local image selection, cancel, invalid image and size limits. Inspect warning, clear and dismissal behavior. No camera. |
| SESSION-01 | All | Both | Check warnings before copy, cancellation, clipboard denial fallback and pending operations during Clear. Use a mock or disposable offline test profile only. Verify Clear while active/hidden, tab switch, reload, Undo, Back/Forward, idle hide at 10 minutes, clear at 15, Extend and Resume timer reset. |
| EXPERT-01 | All | Expert | Check exact custom paths on public examples, malformed components, hardened markers, account or branch changes, valid index endpoints and excessive ranges. Compare against an independent public reference. Inspect key-related gates statically. |
| CLASSIC-01 | B2 | Both | Check B2 consecutive reference handling and stricter address-case/spacing behavior. Distinguish formatting rejection from an identity mismatch. Review legacy guidance and document parity gaps. |
| PAIR-01 | B3, B4 | Both | Check B3/B4 nonconsecutive path selection inside the visible range, edits invalidating prior confirmations, lowercase EVM warning and passphrase remasking. Test references on different branches separately. |
| LITE-01 | B3 | Package | Confirm the documented absence of Wallet Lab and transaction or device workflows, including navigation and shipped components. Verify retained recovery, Expert and guide features separately. |
| PRO-01 | B4 | Expert | Compare physical and digital dice selectors and their supported lengths, adding rolls, method changes, import, single-entry cautions, short, exact and longer records, weak-seed thresholds and batch rejection. Check native, literal and 6-to-0 modes against independent disposable examples. Never infer firmware compatibility. |
| PRO-02 | B4 | Expert | Compare dice-only replay to creation for each rule and length offered. Verify mixing explicitly warns that rolls alone cannot reproduce the words. Check the home and shortcut capability differences without invoking private-key inspection. |
| PRO-03 | B4 | Workbench | Verify fixed-roll Workbench behavior, warnings and supported formats independently from Expert. Confirm differences are accurately described. |
| PC-01 | All | Both | Preserve existing entries after a failed import. Follow the corresponding detailed correction test in the auditor prompt. |
| PC-02 | B4 | Expert | Replay route and shortcut availability. Follow the corresponding detailed correction test in the auditor prompt. |
| PC-03 | B4 | Expert | Accurate confirmation counter. Follow the corresponding detailed correction test in the auditor prompt. |
| PC-04 | All | Both | UTF-8 file handling and limits. Follow the corresponding detailed correction test in the auditor prompt. |
| PC-05 | All | Both | Concealment, QR dismissal and resume. Follow the corresponding detailed correction test in the auditor prompt. |
| PC-06 | B4 | Expert | Short-record warnings on both routes. Follow the corresponding detailed correction test in the auditor prompt. |
| PC-07 | All | Both | ASCII signed shift and accessible hint. Follow the corresponding detailed correction test in the auditor prompt. |
| R2-SPLIT-01 | All | Both | ADD-SPLIT-MASK. Verify every disclosure and the preserved draft after resuming at both lengths. Check QR, explicit re-reveal, history, successful combine and Clear. See auditor prompt. |
| R2-ROLL-01 | All | Both | EX-ROLL-REVIEW. Exercise replacement during review twice in each of physical and hybrid modes. Include failed reads, timing, restart and the 30-second expiration. See auditor prompt. |
| R2-REST-01 | B2 | Both | ADD-REST. Compare both distributed forms and all Classic guidance against actual rehearsal and trusted failure and recovery behavior. See auditor prompt. |
| R2-REST-CONTROL-01 | B3, B4 | Both | ADD-REST controls. Independently verify the same scenarios in the newer forms, including nonconsecutive references. See auditor prompt. |
| R2-DIGITAL-MASK | All | Both | Digital roll history and the last face require fresh disclosure after Resume. See auditor prompt. |
| R2-AX-01 | All | Both | Keyboard focus must move to safe controls after full-secret QR reveal and dismissal. See auditor prompt. |

## Additional instructions

The first 301 rows preserve R1 assignments in order. Complete the full subcases in the [auditor prompt](../WINDOWS-AUDITOR.md). Each case in Expert and Workbench requires separate evidence. Use the [native procedure](NATIVE-WINDOWS.md) for unresolved Windows obligations, real idle checks, scaling, browser zoom and harness safeguards. Record first observations and repeats separately. The rows are assigned work only.
