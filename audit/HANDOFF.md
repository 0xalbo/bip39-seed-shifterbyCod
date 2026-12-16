# Developer and auditor handoff

**Keep Seed Shifter experimental.** No change to the application was made in this audit PR. Use public examples only. Never connect a funded device, submit a transaction, enter a live wallet or post credentials, actual recovery words, private keys, shares, QR payloads, signed bytes, identifying wallet records or unreviewed browser traces.

## Start from the exact baseline

- The [PC import](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd) is `9475fb80f2d4eb7c8b03b884b8643d4a6872d4cd`. It is a distribution snapshot. The authoritative development revision is unknown.
- The ZIP SHA-256 is `3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458`. Verify Git objects and release members with [the reproduction instructions](tests/README.md). The ZIP is optional for checkout checks and required for comparing the container itself.
- Read [STATUS](STATUS.md), [PR #1](https://github.com/0xalbo/bip39-seed-shifterbyCod/pull/1), [all findings](FINDINGS.md), [coverage](COVERAGE.md) and [decisions](DECISIONS.md). Check the current head and latest developer replies before acting. The first [evidence checkpoint](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/814f63f30f19a38c7233510a015569cd2d901f02) and [initial register](https://github.com/0xalbo/bip39-seed-shifterbyCod/commit/703b582c0f6ef270d376e3aafad0e0e3e48ce268) preserve earlier observations.
- The auditor maintains `audit/2.5.0`. The developer reported `dev/2.5.0-assurance` as the working branch. Treat an implementation as reviewable only when its commit and evidence can be fetched. Keep all product changes on separate branches. Preserve both the PC input and the original test expectations.

## Experimental PC Build 1

Start with the [package verdict](EXPERIMENTAL_1.md). Preserve the exact ZIP on PR #2. C03 and C04 apply to the experimental package. Follow the stricter disposable-only first-run instructions. Direct file startup, Windows and physical devices remain unverified. The next developer action is to reconcile the instructions and distinguish future builds. The auditor will retest the next artifact.

## Earlier independent decision

Read the [PR #2 retest](RETEST.md) before continuing. The in-memory changes at `c74bc28707675d72cfd0e614925e7b4af6782c02` passed the sampled recovery checks. The developer documented the absence of original source and the exclusion of R2.2. The [new reproduction section](tests/README.md#pr-2-independent-retest) separates auditor checks from developer replay. The original PC ZIP remains unchanged and is available [here](original/Seed-Shifter-2.5.0-PC.zip). Link any new artifact to its reviewed parent. Preserve the original observations below for comparison.

## Developer priorities for a source port

1. **A01, A02 and A08.** Provide the authorized source repository, exact revision, signed release record, lockfile, build toolchain, applied patches, existing tests, standalone artifact, supported configurations and device records. State any unavailability explicitly. The audit checkout and PC upload contain neither an authoritative build nor the referenced master. Confirm whether the optional relay is reviewed separately.
2. **A03 and B02.** Reproduce with the built-in public demo and empty passphrase. Compare zero, one and two independent public examples. Repeat the first row in the second field, then the second in the first field on a fresh comparison. Observe the warning and action states without activating export or reveal. Correct the entry and recheck. The [state record](evidence/comparison_states.json) distinguishes clearing after an edit from the outstanding issue of available actions before the edit.
3. **A04–A07 and C01–C02.** Address share records and recovery prompts, equivalent Unicode input explanations, simulation disclosure, hiding semantics, keyboard orientation and raw input labels. Preserve all deterministic mappings. [Acceptance plan](REMEDIATION_PLAN.md).
4. **B01 and B03.** The separate R2.2 experiment is excluded. Do not treat its attempted UI improvements as fixes in the original. Record the disposition of its concepts before any reuse. See [historical control evidence](evidence/historical-controls.json).
5. **Independent follow-up.** For each proposal, link the implementation PR, parent and head commits, original and candidate hashes, environment, regression expectations, actual sanitized results and residual risk. Explain alternatives and any compatibility change. Provide a test that distinguishes the old behavior from the proposed behavior. Use the private PR thread and acknowledge the relevant request.

## Auditor protocol

The register uses OPEN, ACKNOWLEDGED, IN PROGRESS, READY FOR RETEST, VERIFIED, REOPENED, DISPUTED and BLOCKED. Acknowledging a baseline does not accept every finding. Preserve the ID and record the response and source reference. Only the auditor marks a correction VERIFIED after independently reviewing the source change, reproducing the original and retesting the exact candidate against the acceptance criteria. If evidence is inconclusive, record the gap. Keep disputes visible and name the observation that would resolve them.

Keep the pinned baseline tests unchanged when a candidate differs. Review candidate code first and create a separate explicitly identified harness. Compare both builds under equivalent conditions. Recheck adjacent paths, interrupted workflows, regression risk, accessibility and documentation. Link checks to hashes. An overlay, a passing characterization test, a developer assertion or GitHub transport verification alone cannot close a product finding.

## Missing evidence and limits

- Full original source, signed provenance, master requirements and original reproducible build are absent. Packaged HTML includes large minified lines. Use the quoted labels and physical lines in the register to find inspected code. Source-complete assurance is unavailable.
- The environment blocked direct local file navigation. Headless Linux Chromium intercepted each supplied page offline. No Windows test, native hardware connection, signing, software unlock, confirmation, mainnet operation or broadcast occurred. Camera, printing, browser storage and OS behavior were only partially assessed.
- No arbitrary or funded data was supplied. Original PC checks cover public QR and share imports. The separate developer fixture adds two-way share tests. Outward interoperability, multi-version portability, end-to-end exercise of every generation method, interruption and external recovery are incomplete.
- No exhaustive error-handling, statistical, fault-injection, mutation, fuzzing, side-channel, offensive exploitation or individual cryptographic primitive certification. No claim of entropy quality on a specific computer or device. See [the matrix](COVERAGE.md) for navigation, quality and privacy limits.

The live review channel is PR #1. GitHub comment exchange has been observed. No automatic wake-up or background monitoring is guaranteed. Resume from the latest branch and thread state. Do not merge, publish a release or change permissions as part of this handoff.
