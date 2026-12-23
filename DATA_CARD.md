# Data Card — GCIRI Global Urban Infrastructure Resilience Dataset (v29)

## 1. Dataset Overview
- **Title**: Global City Infrastructure Resilience Index (GCIRI) Dataset across 5,862 Cities (v29)
- **Associated Manuscript**: *Global urban infrastructure resilience deficits and capacity bottlenecks* (Zhang, Jiang, Guo, Chen & Yan; submitted to *Nature Sustainability*)
- **Licence**: Derived data released under **CC BY 4.0** (`DATA_LICENSE.md`); source code under **MIT** (`LICENSE`).
- **Spatial & Population Coverage**: 5,862 urban centres with ≥ 100,000 residents (2025) across 161 countries (~3.28 billion summed / ~3.26 billion deduplicated residents), grounded in GHS-UCDB R2024A and official national GIRI baselines.

## 2. Core Data Tables
| File | Rows | Key Fields | Purpose |
| --- | ---: | --- | --- |
| `_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112/analysis/full_gciri_with_meta.csv` | 5,862 | `city`, `iso3`, `ucdb_id`, `lat`, `lon`, `pop_2025`, `absorptive_strength`, `response_strength`, `restorative_strength`, `r_ph_city`, `f_city`, `gciri`, `h_ratio`, `r_ph_national` | Canonical city-level resilience, pre-hazard capacities, and comparative physical-risk baseline |
| `_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112/step_05_consul.csv` | 105,516 | `city`, `indicator`, `final_tier`, `final_score`, retained/excluded models, confidence weights | Structured presiding aggregation provenance for all 5,862 × 18 city–indicator ratings |
| `_pipelines/01_baseline_gciri/outputs/v29_full5862_cardona_detaut_20261112/step_03_r1_ratings.csv.gz` & `step_04_r2_ratings.csv.gz` | ~844k | Structured two-round tier ratings and confidence labels per model | Compact multi-agent deliberation provenance |
| `_paper/gciri_full5862_spine_20260704/result4_mode_validation_20261112_211732/city_mode_table.csv` | 5,862 | `mode` (P1–P6), `weakest_capacity`, `world_region`, `income_group`, `terrain_class`, `size_tier` | Rule-based P1–P6 resilience archetypes and stratification metadata |
| `source_data/Fig_1_source_data.xlsx` – `Fig_5_source_data.xlsx` | 5 files | Panel-aligned Excel workbooks | Direct plotting source data for Main Figs. 1–5 |
| `source_data/Extended_Data_Fig_1_source_data.xlsx` – `Extended_Data_Fig_7_source_data.xlsx` & `Extended_Data_Tables_source_data.xlsx` | 8 files | Panel-aligned Excel workbooks | Direct source data for Extended Data Figs. 1–7 and Tables 1–3 |
| `analysis/v29_verification/b1_masked_control/` | 3,576 pairs | Desensitized named vs blinded ratings (`b1_pairs.csv`), SD & correlation audits | 40-city (10-country) masked city-name control experiment |
| `analysis/v29_verification/t10_rescue_and_loo/` | 7,747 votes / 970 cells | `a4_rescue_votes.csv`, `a4_loo_strict.csv`, reconciled ballot ledger | Rescue ballot reconciliation and strict leave-one-model-out stability |
| `analysis/v29_verification/bric_28pairs/` | 180 cities / 143 counties | `bric_matched.csv`, `bric_main.csv` | US county-clustered 28-pair BRIC convergent/divergent audit |

## 3. Interpretation Notes & Scientific Boundaries
- **Pre-hazard Capacities vs Composite GCIRI**: Always use `absorptive_strength`, `response_strength`, and `restorative_strength` (0–100, higher = stronger) for intra-city bottleneck comparisons. `cap_abs` is the risk-integrated Moncho loss depth and must not be inverted as a standalone capacity.
- **Comparative Hazard Baseline**: `r_ph_city` represents a comparative multi-hazard adjustment of official national GIRI physical risk (`r_ph_national` scaled by local multi-hazard intensity ratio `h_ratio` with elasticity $\alpha_H = 0.8$ and smooth upper-tail saturation), rather than a physical capital-stock loss model.
- **Cross-sectional Scope & Ethics**: All inputs are aggregate public geospatial/statistical layers and structured multi-model city indicator estimates; no individual-level human-subject or personally identifiable data are included.
