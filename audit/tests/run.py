"""Run read-only audit checks, suppressing raw UI and fixture data on failures."""

import argparse
import subprocess
import sys
from pathlib import Path

from verify_release import ROOT, checked_root, verify

SUITES = (
    "math_checks",
    "browser",
    "interface",
    "public_vectors",
    "reopen",
    "qr_public",
    "shares",
)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--git", action="store_true", help="also check the original Git objects"
    )
    cli.add_argument("--zip", type=Path, help="also compare the uploaded PC ZIP")
    cli.add_argument(
        "--compare-evidence",
        action="store_true",
        help="require identical records, including versions, for the original PC release",
    )
    args = cli.parse_args()
    original = checked_root() == ROOT
    if args.compare_evidence and not original:
        cli.error("Evidence comparison applies only to the original")
    identity = verify(args.zip, args.git)
    print(
        f"Verified {identity['verified_files']} release paths for {identity['target']}",
        flush=True,
    )
    suites = SUITES + (("comparison_states", "navigation") if original else ())
    for suite in suites:
        script = Path(__file__).with_name(suite + ".py")
        result = subprocess.run(
            [sys.executable, "-B", str(script)], capture_output=True
        )
        if result.returncode:
            raise SystemExit(
                f"{suite} failed (exit {result.returncode}). Inspect the standalone test locally with disposable fixtures only."
            )
        if args.compare_evidence:
            extension = ".txt" if suite == "math_checks" else ".json"
            if (
                result.stdout
                != (ROOT / "audit" / "evidence" / (suite + extension)).read_bytes()
            ):
                raise SystemExit(
                    f"{suite} output differed from the checked-in record. Check versions and investigate before drawing conclusions."
                )
        print(f"{suite} passed", flush=True)
    print(
        "Baseline observations reproduced. Passing includes reproducing the documented issues."
    )


if __name__ == "__main__":
    main()
