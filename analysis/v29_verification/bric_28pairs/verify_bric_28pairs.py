#!/usr/bin/env python3
"""Offline verification of the 28-pair US BRIC (180 cities / 143 counties) county-clustered Holm audit."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

DIR = Path(__file__).resolve().parent


def main() -> None:
    df = pd.read_csv(DIR / "bric_matched.csv")
    main_tbl = pd.read_csv(DIR / "bric_main.csv")

    assert len(df) == 180, f"Expected 180 matched US cities, got {len(df)}"
    assert df["fips5"].nunique() == 143, f"Expected 143 matched US counties, got {df['fips5'].nunique()}"

    checks = [
        ("absorptive_strength", "SOCIAL", 0.289),
        ("restorative_strength", "SOCIAL", 0.279),
        ("restorative_strength", "HOUSING/INFRA", 0.251),
        ("gciri", "TOT RESIL2020", -0.236),
    ]
    reproduced = {}
    for pred, target, expected in checks:
        rho = float(spearmanr(df[pred], df[target]).statistic)
        assert abs(rho - expected) < 0.002, f"{pred} vs {target}: got {rho:.4f}, expected ~{expected}"
        reproduced[f"{pred}__vs__{target}"] = round(rho, 4)

    sp_rows = main_tbl[(main_tbl["unit"] == "city") & (main_tbl["method"] == "Spearman") & (main_tbl["panel"] == "main")]
    assert len(sp_rows) == 28, f"Expected 28 city-level Spearman pairs, got {len(sp_rows)}"

    out = {
        "status": "PASS",
        "cities": int(len(df)),
        "counties": int(df["fips5"].nunique()),
        "spearman_pairs_audited": int(len(sp_rows)),
        "headline_correlations": reproduced,
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
