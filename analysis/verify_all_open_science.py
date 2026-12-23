#!/usr/bin/env python3
"""Master offline verification runner for GCIRI-Global-Urban-Resilience (v29)."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

CHECKS = [
    ("Mainline diagnostics (5,862 cities)", [sys.executable, "analysis/mainline_diagnostics.py"]),
    ("External non-anchor validation (v29)", [sys.executable, "_code/plotting_v28_full5862/external_validation_v29.py"]),
    ("B1 masked city-name control (40 cities / 3,576 pairs)", [sys.executable, "analysis/v29_verification/b1_masked_control/verify_b1_masked_control.py"]),
    ("T10 rescue ballot ledger & strict LOO replay", [sys.executable, "analysis/v29_verification/t10_rescue_and_loo/verify_t10_rescue_and_loo.py"]),
    ("BRIC 28-pair county-clustered audit (180 cities / 143 counties)", [sys.executable, "analysis/v29_verification/bric_28pairs/verify_bric_28pairs.py"]),
]


def main() -> None:
    expected_sd = [
        *(f"Fig_{i}_source_data.xlsx" for i in range(1, 6)),
        *(f"Extended_Data_Fig_{i}_source_data.xlsx" for i in range(1, 8)),
        "Extended_Data_Tables_source_data.xlsx",
    ]
    missing = [f for f in expected_sd if not (ROOT / "source_data" / f).exists()]
    assert not missing, f"Missing source_data files: {missing}"
    print(f"[OK] All {len(expected_sd)} canonical v29 source_data Excel workbooks present.")

    for label, cmd in CHECKS:
        print(f"\n=== Running: {label} ===")
        res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if res.returncode != 0:
            print(res.stdout)
            print(res.stderr, file=sys.stderr)
            raise SystemExit(f"[FAIL] {label} exited with code {res.returncode}")
        tail = "\n".join(res.stdout.strip().splitlines()[-12:])
        print(tail)
        print(f"[PASS] {label}")

    print("\nALL OPEN-SCIENCE OFFLINE VERIFICATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
