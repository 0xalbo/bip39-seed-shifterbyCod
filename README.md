# bip39-seed-shifterbyCod

## Seed Shifter 2.5.0 PC

This repository contains the unpacked **experimental offline PC release** for review. See [START-HERE.txt](START-HERE.txt) for usage and safety guidance. The original package does not include the full development source, build system, test suite, or optional online relay.

**Use only public test vectors or disposable test data.** Never enter real recovery words, connect a funded device, or commit wallet data. Keep the tool offline.

| File | Purpose |
| --- | --- |
| [index.html](index.html) | Offline launcher. Keep it alongside the `release/` folder. |
| [Expert](release/expert.html), [Workbench](release/workbench.html), [Watch only](release/watch-only.html) | Standalone HTML editions |
| [Recovery card](release/recovery-card.html) and [wallet record](release/wallet-record.html) | Blank printable forms |
| [Notices](Notices/) | Third-party notices, licenses and accompanying source files |

## Verify the audit copy

The uploaded `Seed-Shifter-2.5.0-PC.zip` had SHA-256 `3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458`.
The [checksum list](SHA256SUMS) covers all 82 extracted files. From the repository root, run the following command in Git Bash or Linux.

```sh
sha256sum --check SHA256SUMS
```

A match confirms that the files are unchanged since import. The release is unsigned. These checks do not establish its origin or security.

## Audit handoff

Use the `audit/2.5.0` branch for findings, tests and sanitized evidence under `audit/`. Record the release commit reviewed, checks completed, open questions and next steps in `audit/README.md`. Push checkpoints to the same branch and keep a draft pull request open against `main` so another session can pick up where you stopped.
