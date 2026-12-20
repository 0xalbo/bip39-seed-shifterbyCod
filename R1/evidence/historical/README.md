# Earlier Flexible Dice developer regression suites

These tests apply to the Flexible Dice package only. The older Themes package lacks the live dictionary and flexible roll workflows. Use the separate per-package tests for Themes.

The original scripts were reviewed before execution. The only adaptations change the local browser executable, input filenames, output formatting and test orchestration. The layout script also omits its optional screenshot mode and removes browser clipboard and hardware interfaces from that isolated test context. No application code or expected result was changed. Each baseline scenario and assertion is retained.

The runner checks the outer and inner manifests, verifies the extracted tree against every archive member before and after testing, and uses the bytes inside the ZIPs. Chromium runs headless in offline mode. Playwright intercepts the reserved .invalid origins and returns only the packaged HTML in memory. Unexpected requests abort. This differs from the separate file URL tests. The reference tests use published examples, public synthetic vectors, intentionally invalid records and simulated random draws. They provide no evidence of real device compatibility, OS behavior, secure erasure, randomness quality or signing safety.

| Script | Cases | Scope |
|---|---:|---|
| check.py | 48 | English word entry across six Expert and Workbench pages, including prefix completion, synthetic paste, checksum and state transitions |
| flows.py | 24 | Public Bitcoin and Ethereum examples and two physical dice lengths on each of six pages |
| flexible.py | 74 | B4 Expert physical, digital and combined randomness flows, replay, warning thresholds, paste and input errors with test-only simulated draws |
| other_forms.py | 34 | Keyboard behavior, every dictionary word, hiding suggestions, split forms, Explore and Wallet Lab form controls. The Wallet Lab Open action is never activated |
| layout.py | 88 | B4 Expert masked dice inputs for two flows in four themes at 11 widths from 320 through 1440 CSS pixels |
| public-demo.py | 1 | B4 Expert then Restore through a deep link with a public 50-face example, 12-word fingerprint comparison, route and Clear |

The counts describe regression groups and layout observations. They overlap with other test suites.

## Reproduce

Use a clean offline Linux test environment with Python 3.12, Python Playwright 1.62.0, embit 0.8.0 and a local Chromium executable. Chromium 153.0.8010.12 was used for this run. If using an executable outside Playwright’s default location, set AUDIT_CHROMIUM to its absolute path. Confirm the application ZIP digest against the supplied manifest and extract it to a fresh empty folder. Leave all original archive members and filenames in that tree. No user data or extra files belong there.

From this directory run the following. Adjust the two app paths to your verified package and clean extraction. Use a new output directory for each run. Do not enable Python optimization because these historical checks use assertions.

    python3 -B runner.py /path/to/combined.zip /path/to/extracted /path/to/new-results

Compare the result metadata and suite names in summary.json. Each suite also writes a JSON containing the checks it completed. Repeated test names across editions do not imply distinct public vectors.
