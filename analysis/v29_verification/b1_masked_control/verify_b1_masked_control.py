#!/usr/bin/env python3
"""Offline verification of the 40-city (10-country) masked city-name control experiment."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent


def main() -> None:
    pairs = pd.read_csv(DIR / "b1_pairs.csv")
    sd_tbl = pd.read_csv(DIR / "b1_sd.csv")
    corr_tbl = pd.read_csv(DIR / "b1_corr.csv")
    sample = pd.read_csv(DIR / "sample.csv")

    bal = pairs[pairs["balanced"] == True].copy()
    assert len(bal) == 3576, f"Expected 3576 balanced pairs, got {len(bal)}"
    assert bal["city"].nunique() == 40, f"Expected 40 cities, got {bal['city'].nunique()}"
    assert bal["iso3"].nunique() == 10, f"Expected 10 countries, got {bal['iso3'].nunique()}"

    # City-level means across balanced pairs
    city_means = bal.groupby(["iso3", "city"], as_index=False)[["named", "blind"]].mean()
    # Pooled within-country SD (ddof=1 after demeaning within each country -> sqrt(sum((x-mean_c)^2)/(N-G)))
    n_c = city_means["iso3"].nunique()
    dof = len(city_means) - n_c
    named_res = city_means["named"] - city_means.groupby("iso3")["named"].transform("mean")
    blind_res = city_means["blind"] - city_means.groupby("iso3")["blind"].transform("mean")
    sd_named = float(np.sqrt((named_res ** 2).sum() / dof))
    sd_blind = float(np.sqrt((blind_res ** 2).sum() / dof))
    sd_drop_pct = (1.0 - sd_blind / sd_named) * 100.0

    # Check per-country declines
    per_c = city_means.groupby("iso3")[["named", "blind"]].std(ddof=1)
    countries_declined = int((per_c["blind"] < per_c["named"]).sum())
    assert countries_declined == 10, f"Expected 10/10 countries declining, got {countries_declined}"

    row_all = sd_tbl[(sd_tbl["label"] == "balanced") & (sd_tbl["domain"] == "all")].iloc[0]
    assert abs(sd_named - float(row_all["named"])) < 0.05
    assert abs(sd_blind - float(row_all["blind"])) < 0.05
    assert abs(sd_drop_pct - 74.7) < 0.2

    gdp_row = corr_tbl[(corr_tbl["label"] == "balanced") & (corr_tbl["domain"] == "all") & (corr_tbl["outcome"] == "gdp")].iloc[0]
    assert abs(float(gdp_row["named"]) - 0.887) < 0.002 and abs(float(gdp_row["blind"]) - 0.305) < 0.002

    out = {
        "status": "PASS",
        "cities": int(bal["city"].nunique()),
        "countries": int(bal["iso3"].nunique()),
        "balanced_pairs": int(len(bal)),
        "pooled_within_country_sd_named": round(sd_named, 3),
        "pooled_within_country_sd_blind": round(sd_blind, 3),
        "sd_drop_pct": round(sd_drop_pct, 1),
        "countries_declining": countries_declined,
        "large_vs_secondary_gap_named": round(float(row_all["gradient_named"]), 2),
        "large_vs_secondary_gap_blind": round(float(row_all["gradient_blind"]), 2),
        "gdp_within_country_r_named": round(float(gdp_row["named"]), 3),
        "gdp_within_country_r_blind": round(float(gdp_row["blind"]), 3),
        "sample_rows": int(len(sample)),
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
