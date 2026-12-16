# Private independent review · Seed Shifter 2.5.0 PC

**Use a fresh, trusted file-capable session. Give the reviewer one stage at a time.** Download the files yourself while signed in. Do not share GitHub credentials, authorize repository writes or send this entire page during the blind review. A hosted service receives a copy of uploaded code. Prefer a trusted local workspace. Keep all tests offline with public examples only. Never use real backups, sign transactions, connect a device or send funds.

These links are a GitHub alternative to the prepared three-packet kit. GitHub wraps each repository snapshot in one extra directory. Refer to the root inside that directory as `developer/` or `auditor/` as appropriate. The optional local history, expanded folders and prefilled inventories from the prepared kit are not in these GitHub exports. With this alternative, have the reviewer create its own inventory. The exact commits below prevent subsequent conclusions from entering earlier stages.

## 1 · Independent application review

Give Qwen only these two ZIPs, the [coverage checklist](COVERAGE.csv), the [empty findings template](FINDINGS-TEMPLATE.csv) and the text of [prompt 1](01-PROMPT.txt). Save the first report and its evidence before proceeding.

| Artifact | ZIP SHA-256 |
|---|---|
| [Original 2.5.0 PC](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/2b84295b8424710143a3deb3bcb3181678fbbf05/audit/original/Seed-Shifter-2.5.0-PC.zip) | `3f6f0fc484eaf7feb711f3ad2a4bf098481777aab539a47e2b82ee44b5a8f458` |
| [Experimental PC Build 1](https://github.com/0xalbo/bip39-seed-shifterbyCod/raw/96ba0e57d13d3869b6ee3e76fa11233689cbba96/experimental/Seed-Shifter-2.5.0-PC-experimental.1.zip) | `95754053366b030360b87d50d77a088dd8adb9a84f1a9927e4374d18661027fc` |

## 2 · Implementation and tests

Download the [developer snapshot](https://github.com/0xalbo/bip39-seed-shifterbyCod/archive/96ba0e57d13d3869b6ee3e76fa11233689cbba96.zip) and paste [prompt 2](02-PROMPT.txt). The repository root contains the original PC release. The experimental application is the ZIP under `experimental/`. The full upstream development source was unavailable. Preserve this second report separately.

## 3 · Compare the previous evidence

Download the [audit snapshot](https://github.com/0xalbo/bip39-seed-shifterbyCod/archive/2b84295b8424710143a3deb3bcb3181678fbbf05.zip) and paste [prompt 3](03-PROMPT.txt). Request a finding-by-finding comparison, independent evidence and explicit gaps. Do not infer test success from a filename or a prior report. The 66 checklist rows describe scope, not completed tests.

If only filenames appear or an archive cannot be opened, extract the current stage locally. Use a trusted environment with file access and preserve the reports when moving sessions. Keep the private inputs and outputs out of public issue trackers. An AI assessment cannot substitute for independent human review and native platform testing.
