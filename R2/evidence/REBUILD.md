# Reproduce the Flexible Dice R2 distribution

The build input is the exact packaged R1 application. The repository did not provide the original pre-bundle application tree, compiler configuration, complete dependency graph or matching release lockfile. This is a repeatable transformation of distributed files. It establishes no earlier source provenance. The applications are static and require no setup, build tool, server or network connection to run.

## Identity and repeatability

Use an unmodified checkout of the R2 handoff. Resolve and record the remote commit independently. Work from the repository root. Keep output directories outside the checkout. Never use real inputs. No part of the build invokes the applications.

- R1 input commit `a7a49654663b54a4d977cce6be1fd4705f494e8b`. The input ZIP digest is `a41c6554b4d078de5c8ae1e8cedfd08812fc0cd9ce9750c4517489722781ad0e`.
- R2 application commit `839330e935d093db5f196897c529baff2c8e2969`. The [download manifest](../downloads/SHA256SUMS.txt) also covers the developer report added in the handoff.
- The build used CPython 3.12.14, zlib 1.3.2 and Linux. No third-party build packages. Use this toolchain for byte identity. A different deflater or ZIP platform can change bytes. Run Python without optimization so all assertions execute.
- The builder checks the input digest, ZIP members and manifests, applies guarded edits, recomputes inline CSP hashes and regenerates release labels, archive sizes, launcher digests, nested archives and sums. It uses sorted paths, fixed timestamps and modes, and DEFLATE level 9. Each standalone ZIP has 84 entries. The all-edition ZIP has 258 including the three exact ZIPs and the collection manifest.
- [build.py](build/build.py) owns release text and packaging. [Split](build/split/patch.py), [roll review](build/roll/patch.py) and [QR focus](build/access/patch.py) target the six Expert and Workbench files. [integrity.json](results/integrity.json) lists every packaged digest and before and after hashes for the 30 changed paths. The other 228 paths match R1. [static.json](results/static.json) covers the executable blocks and Blob worker bodies. [dependencies.json](results/dependencies.json) records the shipped third-party notices. The test-only parser has a [separate lock](tests/checks/package-lock.json).
- Two clean builds matched. A third build using the handoff scripts matched the Git application tree and four downloads. The verifier also checked the content of the freshly extracted ZIPs. A trusted digest still needs a separate source.

### Rebuild using Bash and Python

Choose an empty working directory for every run. The example uses a fresh temporary directory. SHA checks use GNU coreutils. Windows readers can use the [read-only verifier](../windows/VERIFY-R2.ps1) as described in the [Windows instructions](../WINDOWS-AUDITOR.md).

```bash
set -eu
ROOT="$PWD"
OUT="$(mktemp -d)"
E="$ROOT/R2/evidence"
R1="$ROOT/R1/downloads/Seed-Shifter-Flexible-Dice-R1-All.zip"
ALL="$ROOT/R2/downloads/Seed-Shifter-Flexible-Dice-R2-All.zip"
(cd R2 && sha256sum --strict --check SHA256SUMS)
(cd R2/downloads && sha256sum --strict --check SHA256SUMS.txt)
(cd R2/evidence && sha256sum --strict --check SHA256SUMS)
(cd R2/windows/fixtures && sha256sum --strict --check SHA256SUMS)
python3 -B "$E/build/build.py" "$R1" "$OUT/rebuild"
python3 -B "$E/build/verify.py" "$R1" "$ROOT/R2" "$OUT/rebuild" "$OUT/Étude 雪 offline" "$OUT/integrity.json"
cmp "$OUT/integrity.json" "$E/results/integrity.json"
APP_ROOT="$OUT/Étude 雪 offline/Flexible-Dice"
export ROOT OUT E ALL APP_ROOT
```

The root manifest covers the whole handoff except itself and the independent results subtree. Nested application, fixture, download and evidence manifests are included. A fresh Windows report gets its own SHA256SUMS. Record the hash of the R2 root manifest externally.

## Check recorded results before attempting a rerun

These commands inspect sanitized output. They do not generate or reveal any wallet material. The first Firefox Split record intentionally includes incomplete attempts. Compare it with the two serial runs.

```bash
T="$E/tests"
R="$E/results"
(cd "$R" && python3 -B "$T/check-core.py")
python3 -B "$T/split/summarize.py" "$APP_ROOT" "$R/split"
python3 -B "$T/full/verify.py" "$APP_ROOT" "$R"/full/*R2-chromium-1.json "$R"/full/*R2-firefox-2.json
python3 -B "$T/rest/check_records.py" "$R/rest/06-r2-pairs.json" "$R/rest/09-r2-reference.json" "$R/rest/08-r2-limits.json"
python3 -B "$T/coverage.py" "$OUT/crosswalk"
cmp "$OUT/crosswalk/DEVELOPER-COVERAGE.csv" "$R/DEVELOPER-COVERAGE.csv"
cmp "$OUT/crosswalk/EVIDENCE-INDEX.csv" "$R/EVIDENCE-INDEX.csv"
```

The index is a review record with explicit human adjudications. It is not a substitute for test execution. Reconcile all checks to the raw sanitized reports. The independent auditor should make fresh observations and use only the blank template.

## Developer test environment

The recorded comparison used Node 24.22.3 with Playwright 1.63.0, Chromium 153.0.8010.12, Firefox 155.0 and guarded WebKit 26.6. A separate Chrome for Testing 153.0.8010.12 process supplied the tab control. The historical Python runner used Playwright 1.62.0 and the same Chromium headless shell. Reference libraries included mnemonic 0.21, embit 0.8.0, eth-keys 0.8.0, shamir-mnemonic 0.3.0, Pillow 13.0.0 and zxing-cpp 3.2.2. Acorn 8.18.0 was used for offline syntax analysis. Only the parser has a new package lock. These versions describe the test environment, with no claim of an exact archived full environment.

Prepare and inspect test dependencies separately before going offline. Set OFFLINE_PYTHON to the full path to an isolated Python with the reference packages installed. Make the Node packages resolvable in each scratch folder, for example via NODE_PATH. Use a separate, unsynced test environment with external traffic denied. Use no personal profiles, wallet material, hardware, cameras, signing, key inspection or transfers. Review [the harness notes](HARNESS.md) first. Developer harnesses can intentionally exercise browser restrictions and simulated time. Keep the Windows audit separate.

### Repeat the core runs

Copy the script tree into a fresh directory for each engine. The Firefox tree contains overrides for the second pass. The archived initial parallel attempts used the default driver before the overrides. Historical Python requires the public fixture libraries and a locally installed Playwright browser. AUDIT_CHROMIUM can name the matching local headless shell. Retain every attempt separately.

```bash
export RELEASE=Flexible-Dice RUN_ID=Flexible-Dice BUILD_ROOT="$APP_ROOT"
for ENGINE in chromium firefox
do
  export ENGINE
  RUN="$OUT/$ENGINE"
  cp -R "$T/regression" "$RUN"
  if [ "$ENGINE" = firefox ]; then cp -R "$T/regression-firefox/." "$RUN/"; fi
  mkdir "$RUN/targets"
  cp -R "$APP_ROOT" "$RUN/targets/Flexible-Dice"
  (
    cd "$RUN"
    for test in pc05 imports shift dice
    do
      node "focused/$test.cjs"
    done
    node shift/test.cjs Flexible-Dice "$ENGINE"
    node watch/run.cjs
    node split/split.cjs
    node privacy/check.js "privacy/flexible-$ENGINE.json"
    node check_launch.cjs "$ENGINE" Flexible-Dice
    node guides/test.cjs
    if [ "$ENGINE" = chromium ]; then
      node guarded.cjs webkit Flexible-Dice
      node dice/dice.cjs "$APP_ROOT" dice-Flexible.json
      node dice/compare.cjs "$APP_ROOT" comparison-Flexible-Dice.json
      node function/restore.cjs
      node known_dice.cjs
      node check_import.cjs
      node state.cjs
      node shift/notation.cjs Flexible-Dice
      python3 -B historical/runner.py "$ALL" "$APP_ROOT" hist-out
    fi
  )
done
```

The historical runner uses local archive bytes supplied via intercepted routes. Four former Wallet Lab form-only checks were excluded to respect the static-only scope. No other collection was tested. R1's cross-collection identity utility is outside R2. R2 integrity uses the exact builds and manifests above.

### Additional drivers

Run each group in a new scratch copy. Follow [Split](tests/split/NOTES.md), [replacement and digital dice](tests/roll/README.md), [Restore and Explore](tests/rest/README.md), [creation and QR](tests/full/README.md) and [accessibility and navigation](tests/access/README.md). Use the verified R2 application directory and [fixture folder](../windows/fixtures). The navigation tests expect B2, B3 and B4 alongside the combined folder. Always select new output names.

```bash
node "$T/checks/static.cjs" "$ROOT/R1/Flexible-Dice" "$APP_ROOT" "$OUT/static.json"
for engine in chromium firefox
do
  node "$T/checks/extra.cjs" "$APP_ROOT" "$engine" "$OUT/extra-$engine.json"
  node "$T/checks/network.cjs" "$APP_ROOT" "$engine" "$OUT/network-$engine.json"
done
node "$T/checks/idle.cjs" "$APP_ROOT" "$OUT/idle.json"
```

Leave the machine awake and undisturbed for the full wall-clock test. The tab pilot and local-pipe control are retained for review. They are specialized Linux automation, unsuitable for personal hosts. Use normal physical tab switching with default browser protection on Windows. Test output size, process timing and exact browser events can vary. A rerun must preserve interruptions and investigate them.
