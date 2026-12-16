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
