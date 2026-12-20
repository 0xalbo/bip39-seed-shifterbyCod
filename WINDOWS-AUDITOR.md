# Independent Windows audit · Flexible Dice R3 and Ethereum Broadcaster

Please perform two independent reviews. Preserve the original candidates and developer evidence. Publish sanitized observations to GitHub in separate commits and return both report links. The repository is public. Never use real wallets, keys, seeds, signed transfers, connected devices or funds. Never sign, submit or broadcast anything, even on a testnet.

| Track | Exact scope | Where to publish |
|---|---|---|
| [A · Offline R3](R3/WINDOWS-AUDITOR.md) | Existing **403** assignments for B2 Classic, B3 Lite and B4 Pro | [r3-windows-results](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/r3-windows-results/R3/windows/results) |
| [B · Broadcaster 0.1.0](Ethereum-Broadcaster/windows/README.md) | New **72** assignments covering the separate experimental Ethereum companion | [ethereum-broadcaster-windows-results](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/ethereum-broadcaster-windows-results/Ethereum-Broadcaster/windows/results) |

**What changed** · The companion was packaged separately after the R3 handoff. The R3 instructions exclude it from the 403 checks. Its ZIP README refers to that earlier scope. This assignment adds a separate simulation-only review. The B2, B3 and B4 application bytes, original audit kit and existing results destinations are unchanged. The broadcaster includes a real submission path. Test it only with synthetic examples and in-memory mocks, with external traffic blocked.

## Start here

1. Check the exact repository and both sets of branch heads before work. Read the complete linked instructions for each track, including their publication rules. Review scripts before execution. Check for existing completed work or an active run against each exact commit. Continue your existing run if already underway. Preserve and link a completed, independently evidenced run rather than duplicating it. Never treat developer results as independent evidence.
2. For A, follow the [original full instructions](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/844d6ba048107c0a997a5b378bcdcd9c1cc4c674/R3/WINDOWS-AUDITOR.md) on handoff `844d6ba048107c0a997a5b378bcdcd9c1cc4c674`, application `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`. Use its own checkout, offline workspace and output sheet. Preserve additional controls outside the 403. Return three separate offline-practice verdicts.
3. For B, use a separate clean checkout and disposable Windows profiles. Follow [the broadcaster procedure](Ethereum-Broadcaster/windows/README.md), [all 72 assignments](Ethereum-Broadcaster/windows/COVERAGE.csv) and [publication guide](Ethereum-Broadcaster/windows/results/README.md). Compare the B4 export schema statically with synthetic inputs only. Never move wallet materials between environments. Return one separate simulation verdict.
4. If a track is blocked, report the exact missing evidence or capability and continue independent safe work. Retain first failures and any repeats. Report additional findings separately, with reproducible sanitized steps, affected build and severity. Avoid edits to applications, old reports, branches outside the authorized destinations, permissions, releases or tags. Never force-push or merge.
5. Return the four verdicts, exact application and handoff SHAs, first and final counts per track, blocked IDs, findings, residual risks and verified commit-pinned report URLs. Distinguish substantial defects from cosmetic suggestions. Explicitly leave real-funds use, live providers and physical device compatibility unapproved.
