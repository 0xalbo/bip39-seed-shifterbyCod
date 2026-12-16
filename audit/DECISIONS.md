# Audit decisions and questions

Scope is the PC distribution at `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. These are audit positions and proposed acceptance tests. The developer owns implementation choices. Revisit each decision when the cited assumption changes.

| Decision | Alternatives considered | Position and trade-off | Evidence that would change it |
|---|---|---|---|
| D01 · Preserve the distributed bytes | Edit generated HTML, or keep source work separate | Keep every original byte and verify its manifest. A generated patch is quick but cannot establish the authoritative build. Separate source and build verification costs setup time and protects reproducibility and legacy mappings. | Authenticated source, revision, dependency set and reproduced release. A01–02. |
| D02 · Compare independent records | One generic success, count-aware status, or require two records for any viewing | Prefer explicit counts and paths with an incomplete state for one match. Preserve diagnostic inspection when only one historical record exists. Two adjacent paths do not establish the origin of an arbitrary wallet. | A user walkthrough and tests covering zero, partial, two, nonconsecutive, practice and wrong references. A03. |
| D03 · Separate diagnosis from reuse | Hide all output, allow every action after a warning, or retain diagnostics while limiting reuse | Prefer the last option. It aids diagnosis without encouraging export or disclosure of an unintended result. A separate diagnostic view is acceptable if it offers equivalent protection. More branching adds tests. | Demonstrate comparable safety and usability through incorrect first and second records, fresh correction and interruption. B02. |
| D04 · Preserve mappings | Redesign entropy or passphrase conversion, or correct unsupported claims while preserving existing formats | Preserve mappings until justified evidence supports change. The current public outputs match. A new format can impair recovery. Avoid extra dependencies or calculations without quantified benefit. | Independent source review and a compatibility corpus across versions, migration plan, measured performance and regression evidence. A04–05. |
| D05 · State operational limits | Generic privacy label, “locked” wording, or describe each action | Describe ordinary hiding, clearing and lab exit separately. Describe simulation status at device choice. This costs interface space but avoids implying authentication, erasure or hardware support. | Native state-transition and device evidence, plus comprehension testing. A06–08. |
| D06 · Separate review from product | Promote local R2.2, backport generated text, or preserve observations only | Preserve observations. A stricter instruction in R2.2 conflicts with active workflows. The developer agrees to exclude it. Any future preview-only edition needs an explicit technical boundary and separately verified records. | Source implementation and reproducible artifact with preview and recording behavior tested. B01, B03. |
| D07 · Release recommendation | Recommend from test counts, or require independent origin, platform and operational evidence | NOT READY. Repeated public checks support narrow compatibility claims. They do not establish host trust or randomness. | Resolve or formally scope remaining findings, verify source and release bytes, complete supported-device and recovery QA, then review the exact candidate independently. |

## Coordination history

The [auditor checkpoint](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772863488) requested independent evidence. The [developer acknowledged](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772868679) the same 82-file baseline, missing build inputs and local browser constraint. The [auditor acknowledged receipt](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7772940131), published the register and requested comparison-state evidence. No substantive disagreement was established at that checkpoint. Keep disagreements visible with both proposals, the discriminating test and its result.

## Developer review decisions

The [developer request](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1#issuecomment-7774170371) and [auditor response](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/2#issuecomment-7774215163) concern the [exact review fixture](RETEST.md).

| Decision | Alternatives and rationale | Revisit when |
|---|---|---|
| D08 · Scoped retry | Keep diagnostic rows. A failure against two trusted records needs a fresh pair. Letting separate successes accumulate would imply continuity across edited settings. Permanently suppressing all actions on a one-record check would strand users with one historical record. A corrected single is partial, with the other path unchecked. | Test a safer and comprehensible way to compare nonconsecutive records together. A new form currently starts fresh. |
| D09 · Share test evidence | Prefer the developer's two-way reference test over relying on self-recovery alone. Add different public inputs, cross-edition pairs and both length orders. Shared reference libraries limit independence. | A different implementation, new profile or actual wallet migration is proposed. |
| D10 · Separate review and release | The pinned fixture gives reproducible feedback without altering the imported release. The builder depends on exact packaged strings and cannot replace the missing authoritative build. Exclude R2.2 under D06. | Authenticated source or an installable candidate is provided. Repeat applicable checks on its exact bytes. |

## D11 · Experimental release boundary

Preserve [Build 1](EXPERIMENTAL_1.md) by digest. Reusing the seven unchanged pages preserved the prior review, but adding an external first-run note introduced conflicting instructions. Prefer consistent guidance and visible build identification over continuing the mismatch for the sake of unchanged hashes. Reissue with a new identifier and repeat all affected checks. The existing archive remains an experimental test artifact only.
