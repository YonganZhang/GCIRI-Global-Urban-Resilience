#!/usr/bin/env python3
"""Offline verification of T10 rescue ballot reconciliation and strict leave-one-model-out stability."""
from pathlib import Path
import json
import pandas as pd

DIR = Path(__file__).resolve().parent


def main() -> None:
    votes_meta = json.loads((DIR / "a4_votes.json").read_text(encoding="utf-8"))
    rv = pd.read_csv(DIR / "a4_rescue_votes.csv")
    rc = pd.read_csv(DIR / "a4_rescue_check.csv")
    rec = pd.read_csv(DIR / "a4_reconciled.csv")
    loo = pd.read_csv(DIR / "a4_loo_strict.csv")

    assert len(rv) == 6934 == votes_meta["rescue_slots"], f"Expected 6,934 kept rescue slots, got {len(rv)}"
    assert len(rc) == 970, f"Expected 970 rescued cells, got {len(rc)}"
    if "match" in rc.columns:
        assert bool(rc["match"].all()), "Rescue tier mismatch detected"

    # Exact cell and ballot reconciliation across ordinary + rescue + fallback routes
    assert int(rec["cells"].sum()) == 105516
    assert int(rec["tier_matches"].sum()) == 105516
    assert int(rec["actual_used"].sum()) == 677390
    assert int(rec["valid_R2"].sum()) == 758984

    sd_reduction_pct = (1.0 - votes_meta["sd_median2"] / votes_meta["sd_median1"]) * 100.0
    assert abs(sd_reduction_pct - 55.5) < 0.1

    models = loo[loo["model"] != "none"].copy()
    assert len(models) == 8
    mean_tier_ret = float(models["pct"].mean())
    min_tier_ret = float(models["pct"].min())
    max_tier_ret = float(models["pct"].max())
    min_rest = float(models["rest_pct"].min())
    max_rest = float(models["rest_pct"].max())
    assert 99.3 <= mean_tier_ret <= 99.5
    assert 59.7 <= min_rest <= 59.9 and 61.3 <= max_rest <= 61.5

    out = {
        "status": "PASS",
        "total_cells_verified": int(rec["cells"].sum()),
        "exact_tier_matches": int(rec["tier_matches"].sum()),
        "kept_rescue_slots": int(len(rv)),
        "rescued_cells": int(len(rc)),
        "used_ballots": int(rec["actual_used"].sum()),
        "original_valid_r2_ballots": int(rec["valid_R2"].sum()),
        "median_sd_reduction_pct": round(sd_reduction_pct, 1),
        "strict_loo_mean_tier_retention_pct": round(mean_tier_ret, 2),
        "strict_loo_tier_retention_range_pct": [round(min_tier_ret, 2), round(max_tier_ret, 2)],
        "strict_loo_restorative_weakest_range_pct": [round(min_rest, 2), round(max_rest, 2)],
    }
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
