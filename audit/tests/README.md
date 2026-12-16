# Reproduce the audit safely

The default target is the unchanged PC release in this repository. These are **characterization tests**. Some assertions deliberately require the documented problem to be present. A passing run reproduces observations. It cannot qualify a changed release. Every test checks the original file hashes before loading the app. A subsequent candidate needs its own identified fixture and acceptance tests.

Use a disposable isolated Linux environment without wallet profiles, signing devices, credentials, sync or extensions. No real data is needed. Install the dependencies in a separate environment first. Run the tests offline. No service, signing, unlock, actual transaction, funded device, real key, external camera, clipboard, printer, screenshots or saved QR images are needed.

## Environment

The recorded runs used Python 3.12.14, Playwright 1.62.0 and system Chromium 156.0.8078.79 on Debian Linux. Set AUDIT_CHROMIUM to the trusted executable if its name is not chromium. The pinned packages are for tests only. Use a full clone with original Git objects and unmodified line endings. Run from the repository root in Bash. Supply the optional original ZIP path through ZIPFILE.

```bash
python3 -m venv ../seed-shifter-audit-env
source ../seed-shifter-audit-env/bin/activate
python -m pip install -r audit/tests/requirements.txt
python -m pip check
sha256sum -c SHA256SUMS
python -B audit/tests/verify_release.py --git
python -B audit/tests/run.py --git --compare-evidence
```

When the uploaded ZIP is available, compare all members, CRCs and the pinned digest with this additional command. The single verification script works with the Python standard library alone.

```bash
python -B audit/tests/verify_release.py --git --zip "$ZIPFILE" | cmp - audit/evidence/release.json
```

The runner compares the nine standard outputs below with the checked-in records. Omit `--compare-evidence` to run assertions without requiring identical browser versions and output bytes. Omit `--git` to check only working files against the pinned manifest if the original Git objects are unavailable. Run an individual test using `python -B audit/tests/interface.py` or the corresponding script. The wrapper suppresses raw browser errors. Keep individual diagnostics local.

| Script | What it checks | Evidence |
|---|---|---|
| math_checks.py | Integer rejection bounds, ideal dice and XOR models, Unicode, legacy inverse, deterministic frequency illustration | [Arithmetic](../evidence/math_checks.txt) |
| browser.py | Six page policies and hashes, sampled storage and network markers, masking, clearing, virtual idle, QR dialog, print CSS and lab exit | [Browser](../evidence/browser.json) |
| interface.py | Original defaults and prompts, zero/one/two/mismatch/practice states, Unicode, mask warning, blank forms and page widths | [Controls](../evidence/interface.json) |
| public_vectors.py | Public zero-input Bitcoin and EVM examples against bip-utils, plus Watch only | [Comparisons](../evidence/public_vectors.json) |
| reopen.py | Both legacy demos and fresh-context descriptor import checked with embit | [Descriptors](../evidence/reopen.json) |
| qr_public.py | Segno numeric and binary examples using local image input | [QR](../evidence/qr_public.json) |
| comparison_states.py | Wrong first and wrong second reference, control visibility and corrected comparison on the original | [Transitions](../evidence/comparison_states.json) |
| navigation.py | Narrow viewports, exposed control names and keyboard focus on the original | [Navigation](../evidence/navigation.json) |
| shares.py | Fresh disposable reference shares from shamir-mnemonic, all two-member choices | [Pair imports](../evidence/shares.json) |

The vector IDs in the two full editions use the same order. Cases 1–15 cover five lengths in word, hex and binary modes. Cases 16–30 cover the remaining network, branch and Bitcoin script combinations. Cases 31–33 cover three EVM layouts, 34–37 cover manual passphrases and 38 is a custom path. Watch only has its own case 1. All generated examples use fixed public inputs. Share randomness changes per run. The report records outcomes without retaining shares or addresses. The browser receives the pinned pages through Playwright request interception at a local in-memory origin with offline mode and service workers blocked. Other intercepted requests are aborted. This differs from direct Windows file use.

## Historical comparison only

The R2.2 UI experiment is excluded from this branch. If its exact archived extraction is separately available, set AUDIT_REVIEW_DIR for a single invocation. The helper requires all 76 unchanged files and the six known replacement digests. It never applies changes. Leave this variable unset during original verification.

```bash
AUDIT_REVIEW_DIR="$REVIEW_DIRECTORY" python -B audit/tests/interface.py | cmp - audit/evidence/historical-controls.json
```

The optional historical run omits the two original-only follow-up suites. The historical comparison and reference fingerprints are outside the nine-output comparison. The former preserves the scope of B01 and B03 even without the experiment. Never substitute the experiment for production evidence.

## PR #2 independent retest

These checks are separate from the nine PC characterization suites. Use two clean clones and separate Python environments for auditor and developer packages. The developer package list pins a different charset-normalizer version. Fetch the reviewed history first and inspect the [implementation and tests](https://github.com/0xalbo/bip39-seed-shifterbyCod/tree/c74bc28707675d72cfd0e614925e7b4af6782c02) before running any code. The builder executes Python. Use a disposable system with no personal data, no network during checks and a trusted local Chromium. Leave Python assertions enabled. Never post raw failures or temporary browser files.

From the audit checkout, set DEV to a full clone of the developer repository. The commands below assume a new destination and two fresh environments.

```bash
set -euo pipefail
DEV="$(pwd)/../seed-shifter-dev-replay"
git clone --branch dev/2.5.0-assurance --no-tags https://github.com/0xalbo/bip39-seed-shifterbyCod.git "$DEV"
FIRST=568ae843d998ecb3bd6c5b94ce07029f07929322
UPDATED=c74bc28707675d72cfd0e614925e7b4af6782c02
git -C "$DEV" switch --detach "$UPDATED"
python3 -m venv ../review-auditor
python3 -m venv ../review-developer
AUD="$(pwd)/../review-auditor/bin/python"
REPLAY="$(pwd)/../review-developer/bin/python"
"$AUD" -m pip install -r audit/tests/review-requirements.txt
"$REPLAY" -m pip install -r "$DEV/tests/requirements.txt"
"$AUD" -m pip check
"$REPLAY" -m pip check
```

Disconnect before running tests. The auditor helper reads the selected Git object without using uncommitted developer files. It checks all 82 inputs, the seven output digests, inline policy hashes and unchanged policy directives. Only the developer builder and its dependencies are imported. The four auditor suites have their own assertions. Repeating the comparison on the first fixture tests the change in guidance. The original PC pages used for comparison must also be intact in the audit checkout.

```bash
"$AUD" -B audit/tests/verify_release.py --zip audit/original/Seed-Shifter-2.5.0-PC.zip --git | cmp - audit/evidence/release.json
"$AUD" -B audit/tests/review_comparison.py "$DEV" --first
for suite in comparison guidance focus shares; do
    "$AUD" -B "audit/tests/review_$suite.py" "$DEV"
done
```

Expect [these aggregate results](../evidence/retest/). Browser geometry and version fields can vary. Share generation uses fresh randomness on fixed public inputs. Only counts are saved. No raw values or screenshots are required. For a separate replay of the developer's own suite, run in the clean disposable clone. The later dependency set covers both revisions.

```bash
(
    cd "$DEV"
    for rev in "$FIRST" "$UPDATED"; do
        git switch --detach "$rev"
        test "$(git rev-parse HEAD)" = "$rev"
        "$REPLAY" -B tests/verify_baseline.py
        "$REPLAY" -B -m development.fixture | cmp - development/REVIEW_SHA256SUMS
        sha256sum development/REVIEW_SHA256SUMS
        "$REPLAY" -B -m unittest discover -s tests
    done
)
```

Passing includes characterization of the original behavior. Follow [the independent verdict](../RETEST.md) for precise boundaries.

## Experimental PC Build 1

Use the [exact ZIP](https://github.com/0xalbo/bip39-seed-shifterbyCod/blob/96ba0e57d13d3869b6ee3e76fa11233689cbba96/experimental/Seed-Shifter-2.5.0-PC-experimental.1.zip) and the two environments described above. In a clean developer clone fetch the pinned commit before disconnecting. Review the developer packager and tests before executing them. Use an empty disposable environment with no devices, no private data and no network. For the auditor checks only, the ZIP and audit checkout suffice.

From the audit repository root, set ZIP to the downloaded archive or its location in the clean developer clone. The independent package path never imports developer Python. It checks the ZIP against a fixed digest **before** any extraction, verifies all 84 files and supplies the seven reviewed files from a new temporary directory. There is no fallback to a rebuilt page. Older fixture mode remains available without `--package`.

```bash
set -euo pipefail
ZIP="$DEV/experimental/Seed-Shifter-2.5.0-PC-experimental.1.zip"
"$AUD" -B audit/tests/experimental_launcher.py "$ZIP"
for suite in comparison shares guidance focus; do
    "$AUD" -B "audit/tests/review_$suite.py" --package "$ZIP" | sha256sum
done
```

Check [the launcher outcome](../evidence/experimental-1/launcher.json) and [the run record](../evidence/experimental-1/replay.json). The launcher attempts direct local navigation once, then tests five links in a separate offline context with intercepted documents. A browser policy denial is recorded separately. It does not establish local-file support. No browser policies should be changed. The four output hashes refer to the existing sanitized records under `audit/evidence/retest/`. The focus record identifies the revision of the seven reviewed **inputs**. The new run record identifies the **package** revision. Differences in browser versions and geometry require inspection.

For separate developer suite reproduction, run from a clean disposable clone at the exact package revision. The sibling checksum file, original import and developer build scripts are required for these commands.

```bash
(
    cd "$DEV"
    test "$(git rev-parse HEAD)" = 96ba0e57d13d3869b6ee3e76fa11233689cbba96
    test -z "$(git status --porcelain)"
    (cd experimental && sha256sum -c Seed-Shifter-2.5.0-PC-experimental.1.zip.sha256)
    "$REPLAY" -B -m development.package --check
    build_dir=$(mktemp -d)
    "$REPLAY" -B -m development.package --output "$build_dir"
    cmp "$ZIP" "$build_dir/Seed-Shifter-2.5.0-PC-experimental.1.zip"
    "$REPLAY" -B -m unittest discover -s tests -v
)
```

Keep raw console output local. Never submit credentials, generated shares, actual recovery phrases or browser traces. Use [the package verdict](../EXPERIMENTAL_1.md) to interpret the scope.
