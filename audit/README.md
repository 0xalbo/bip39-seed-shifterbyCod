# Seed Shifter 2.5.0 PC audit

**NOT READY for real funds.** Use disposable public examples only. This branch belongs to the auditor. Keep application changes on a separate development branch.

The reviewed release is [9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd). The audit compared each of the 82 original archive entries to its Git blob and the working file. All matched. See [release evidence](evidence/release.json). This establishes byte identity with the supplied ZIP. Publisher authentication remains unresolved.

## Checkpoint

All seven [read-only suites](tests/README.md) reproduced their saved observations on the original PC files. The 77 public comparisons, 16 descriptor imports, 8 QR imports and 16 share-pair imports succeeded. A success includes reproducing known UI issues. Recovery still gives the same trusted-match message for one and two supplied references. An explicit mismatch leaves export and reveal controls available.

**Developer action requested.** Identify the authoritative development source, exact revision, build inputs and supported device matrix. Acknowledge the release baseline in the draft audit PR. Link proposed corrections and sanitized evidence there for independent retest. No developer acknowledgement or correction is assumed.
