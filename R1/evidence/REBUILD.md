# Reproducing R1

Work in a fresh offline directory with disposable public examples only. No app, dependencies or original ZIPs are included in this evidence archive. Scripts target the packaged HTML and require the original inputs listed in the report. The original archive filenames and SHA-256 values are also pinned in build/build.py. Keep the originals separate from test outputs.

## Build

Use Python 3.12 with assertions enabled. From the archive root, put the two original ZIPs in inputs with filenames Seed-Shifter-Flexible-Dice-All.zip and Seed-Shifter-Themes-All.zip. Run the following in a fresh workspace.

    python3 build/build.py inputs tests/targets
    python3 build/build.py inputs build-pass2

The builder produces R1 files under the original archive names in the new output directories. The distributed R1 files have more descriptive download names. Compare SHA-256, including the per-edition ZIPs, against the R1 report. ZIP compression may vary across zlib builds. Rebuilds here used the same Linux environment. To repeat the extra independent digest checks in build/independent.py, arrange a temporary copy with inputs, suite/targets and build/pass2 relative to the working directory. Use the output of the two builds for the latter two paths.

## Results

Check SHA256SUMS from the root of this evidence archive. Inside results, run the following to check recorded outcomes. This verifies the evidence and does not execute the application.

    python3 verify.py

The failure of the WebKit file URL control with offline emulation is deliberately preserved. The launch-webkit files record that blocked mode. The guarded-launch-webkit files are the completed layout runs. A false value in an observation may mean an action was blocked as intended. results/results.json covers the B4-only PC-02, PC-03 and PC-06 regressions. results/pc05, pc07 and imports files cover the other regressions. The three experimental editions remain unapproved for live use.

## Rerun

Use an isolated, offline test environment with local Playwright browsers. The primary environment used Node 24.22.3, Playwright 1.63.0, Python 3.12.14, mnemonic 0.21, embit 0.8.0, eth-keys 0.8.0 and a Keccak backend. Activate that Python environment and make Playwright available to Node. Start from the root of the unpacked evidence after building into tests/targets. Tests write new JSON inside tests. Use a fresh output tree for each run.

```sh
export Z="$PWD"
export OFFLINE_PYTHON="$(command -v python3)"
cd tests
python3 -c "from mnemonic import Mnemonic; print(*Mnemonic('english').wordlist,sep=chr(10))" > shift/public.txt
node checker_test.cjs
node inert_test.cjs
for r in Themes Flexible-Dice
do
    export APP_ROOT="$PWD/targets/$r" RELEASE="$r" BUILD_ROOT="$PWD/targets/$r" RUN_ID="$r"
    node check_launch.cjs chromium "$r"
    node check_launch.cjs firefox "$r"
    node check_launch.cjs webkit "$r"
    node guarded.cjs webkit "$r"
    node function/restore.cjs
    node privacy/check.js "privacy/$r-chromium.json"
    node shift/test.cjs "$r"
    node shift/notation.cjs "$r"
    node dice/compare.cjs "$APP_ROOT" "comparison-$r.json"
    node focused/imports.cjs
    node focused/pc05.cjs
    node focused/shift.cjs
done
node focused/dice.cjs
node dice/dice.cjs targets/Flexible-Dice dice-Flexible.json
node check_import.cjs
node state.cjs
node known_dice.cjs
node watch/run.cjs
node split/split.cjs
node guides/test.cjs
```

See historical/README.md for the separate Python Playwright suites and their environment. The recorded results are in results/historical. Check all scenario-level outcomes, including incomplete cases. Some output labels use different run IDs. Public published example addresses in the tests are reference constants. The result files omit the test material. Do not use real wallet inputs.
