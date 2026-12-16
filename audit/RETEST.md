# Independent retest of developer PR #2

**Verdict · The tested recovery behavior passed in the in-memory review build. The original PC release remains NOT READY for real funds.** Opening the launcher in either checkout still loads the original pages. No replacement ZIP, authenticated publisher statement or original development build was supplied. Nothing here authorizes a merge or a release.

## Exactly what ran

| Target | Commit | Result |
|---|---|---|
| Original PC | [9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd) | All 82 paths still match [the original ZIP](original/Seed-Shifter-2.5.0-PC.zip) and [PC evidence](evidence/release.json). |
| Initial developer fixture | [568ae843d998ecb3bd6c5b94ce07029f07929322](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/568ae843d998ecb3bd6c5b94ce07029f07929322) | Developer suite replayed 45/45. Seven output hashes reproduced. Pair retry lacked the later explanation. |
| Updated developer fixture | [c74bc28707675d72cfd0e614925e7b4af6782c02](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02) | Developer suite replayed 55/55. Seven hashes reproduced. Updated Expert and Workbench explain retry. Four independent auditor suites passed. |

[Replay summary with both complete manifests](evidence/retest/replay.json) · [Reproduction guide](tests/README.md#pr-2-independent-retest) · [Developer request](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7774170371)

Neither replay had skips. Counts overlap. Passing the developer suite also means that the original problems were reproduced where the tests require them. No credit is given to the original ZIP for changes in the review fixture.

The developer changes are confined to `development/` and `tests/`. The builder checks the input manifest, substitutes text and behavior in memory, then refreshes inline policy hashes. The [retry change](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/5255968ce7350d0ca288c3febcab67ed169f081a) changes guidance in the reference renderer. Later changes through the reviewed head affect tests and documentation only. The [auditor loader](tests/review_fixture.py) reads the pinned Git objects, checks each original input, verifies all outputs and checks the policy directives and inline hashes. A matching fixture hash establishes identity for this test. It cannot reconstruct source history or authenticate the author.

## Recovery decisions

**A03 and B02 · Verified for the tested forms.** The auditor derived expected public addresses separately using bip_utils and a fixed pattern different from the developer's example. Each build ran 20 comparisons in each of four combinations of Restore or Explore with Expert or Workbench. [First results](evidence/retest/comparison-first.json) and [updated results](evidence/retest/comparison.json) isolate the change in retry guidance.

| User action | Independently observed on the updated fixture |
|---|---|
| Start without a record, check one, rehearse, then check two | Unverified, partial, rehearsal and matched states were distinct. Row labels, paths, counts and public addresses agreed. |
| Supply a wrong first or second trusted record | Both diagnostic rows stayed visible. The result omitted buttons, links, QR details, export controls and word disclosure in all eight pair failures. |
| Remove both records, check indices 0 and 3 individually or switch to rehearsal | The pair stayed unresolved. The revised reminder explains that two consecutive paths must be checked together. The earlier fixture lacked that sentence. |
| Supply a fresh correct trusted pair | The matching rows and relevant controls returned. Editing fields or changing networks cleared stale results. No export or reveal action was activated. |
| Fail a single trusted record | Empty input and rehearsal both kept controls unavailable. A corrected trusted single restored controls with a partial result and the second row explicitly unchecked in all four flows. |
| Use the public example in Explore or Watch only | Public lookup made no recovery comparison. Watch only matched four independently computed receive and change addresses. |

The developer replay also exercised five displayed rows, alternate networks, a custom path, QR imports, and 16 corrected descriptors across BIP44, 49, 84 and 86. All 32 Watch only addresses matched and all 16 edited checksums were rejected. Those descriptor counts come from the replay. The separate auditor script checks the public lookup and control states.

The guard remembers the required count and whether a trusted record was required within the current form. It cannot know that the record is independent or belongs to the same wallet. A new view starts a new comparison. A partial result cannot be treated as two trusted matches. A user with only nonconsecutive records cannot resolve a failed pair through separate single checks. The new text explains this limitation.

**A04 · Verified for the tested English entropy profile.** In the developer replay, 16 pairs worked in each direction with shamir-mnemonic and both editions rejected nine invalid or incomplete cases each. The [auditor suite](tests/review_shares.py) used a descending public pattern with a trailing zero, covered 16 and 32 bytes, and exercised the sole pair of a two-member set and all three pairs of a three-member set. It used the same external libraries as the developer. This is a separate test design with a shared reference implementation.

| Independent check | [Outcome](evidence/retest/shares.json) |
|---|---|
| App to reference, reference to app, app to opposite edition | 16 correct in each direction, 48 total. All 20 generated member profiles and all eight transcription completions checked. |
| Blank set size, missing profile, third member declared in a two-member set | 32, 16 and 16 rejections respectively. No recovered form appeared. |
| Equal identifier, different member indices, valid checksums and unequal lengths | Both orders rejected in both editions, four of four. The reference library parsed the re-encoded inputs before submission. |
| Record sheet | Seven blank share metadata fields. The text excludes words and explains the limits of labels. One page per simulated A4 and Letter layout. |

A pair does not prove the original set size or authenticate a backup. This sample excludes other profiles, real-world transcription, optical scanning, physical print, long-term storage and full external wallet recovery.

## Further checks and disposition

| Finding | Evidence and boundary |
|---|---|
| A01 | [Unsigned notice](evidence/retest/guidance.json) appears at the launcher before Expert and in all three editions. Publisher binding remains BLOCKED. |
| A02, A08 | Original repository and build inputs, independent rebuild, native Windows startup, physical devices, permission behavior and peripherals remain BLOCKED. |
| A05 | Six Wallet Lab entry routes showed NFKD and spacing advice across edits. Both Restore editions matched the independently calculated outputs for five passphrase examples. Equivalent forms agreed and a trailing space changed the result. No account was unlocked. |
| A06 | Simulation-only notices appeared at entry and before device choices in four menus. No hardware compatibility conclusion follows. |
| A07 | [Session tests](evidence/retest/focus.json) passed in three editions. Hide and Escape permitted password-free Resume. Clear removed a marker. Synthetic visibility restored ordinary content automatically. Virtual time checks covered 595, 605 and 905 seconds. Manual hiding exited the lab menu. No claim about actual backgrounding, active drafts or memory erasure. |
| B01, B03 | Developer explicitly excluded the R2.2 experiment. Its historical records remain visible. No preview-only product was tested or accepted. |
| C01 | In both full editions at 320×568, 320×800 and 1280×800, Back focused the named Restore button with a visible outline. Tab reached Split. Forward restored the heading without the marker. At 320×800 the bottom of Split extended by one CSS pixel while its center and focus remained visible. A screen-reader walkthrough remains open. |
| C02 | [Visible and accessible labels](evidence/retest/guidance.json) in the original retained word spacing advice for hex and binary. The fixture corrected both labels, cleared the previous input and limited QR to word mode. Equivalent public examples gave the same result. |

**Next owner · Developer.** Preserve this checkpoint. Link any source port, changed review outputs or new platform evidence on [PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1). For any real candidate provide the exact build inputs, output digests and supported configurations. The auditor will repeat the relevant checks before updating the original product dispositions. Keep experimental use limited to disposable examples.
